"""CLI entrypoint."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .aider import AiderManager
from .config import AppConfig, default_config, load_config, write_config
from .environment import detect_host
from .indexer import build_text_index, semantic_search, text_search
from .logging_utils import configure_logging
from .ollama import OllamaManager
from .output import info, ok, warn
from .packages import PackageInstaller
from .runner import CommandRunner
from .shell import install_shell_block, write_env_file
from .validator import Validator
from .workflows import generate_prompt, print_usage_examples


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lai-dev",
        description="Install, configure, validate, and document a local-first AI developer environment.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--dry-run", action="store_true", help="print planned commands without changing system packages")
    parser.add_argument("--verbose", action="store_true", help="enable verbose logging")
    sub = parser.add_subparsers(dest="command", required=True)

    install = sub.add_parser("install", help="install packages, Ollama, Aider, models, and configs")
    install.add_argument("--with-php", action="store_true", help="install optional PHP helper packages")
    install.add_argument("--skip-models", action="store_true", help="do not pull Ollama models")
    install.add_argument("--with-semantic", action="store_true", help="also pull the embedding model for semantic search")
    install.add_argument("--no-shell-integration", action="store_true", help="do not update bash/zsh profile")

    configure = sub.add_parser("configure", help="write config files and shell integration")
    configure.add_argument("--code-model", help="override default coding model")
    configure.add_argument("--general-model", help="override default general model")
    configure.add_argument("--fast-model", help="override default fast model")
    configure.add_argument("--embedding-model", help="override default embedding model")
    configure.add_argument("--ollama-host", help="override Ollama API URL")
    configure.add_argument("--with-php", action="store_true", help="enable PHP helper defaults in config")
    configure.add_argument("--no-shell-integration", action="store_true", help="do not update bash/zsh profile")

    sub.add_parser("validate", help="run validation checks")
    doctor = sub.add_parser("doctor", help="run validation checks with optional smoke tests")
    doctor.add_argument("--deep", action="store_true", help="run slower connectivity checks, including Aider")
    sub.add_parser("status", help="print host, tool, Ollama, and model status")
    sub.add_parser("update", help="update packages, Aider, and configured models")
    sub.add_parser("show-config", help="print effective configuration")
    sub.add_parser("list-models", help="list recommended and installed Ollama models")
    sub.add_parser("usage-example", help="print practical workflow commands")

    index = sub.add_parser("index", help="build a lightweight local text index for a repository")
    index.add_argument("--project", default=".", help="project path to index")
    index.add_argument("--chunk-lines", type=int, default=80, help="lines per index chunk")
    index.add_argument("--max-file-bytes", type=int, default=500_000, help="skip files larger than this")

    search = sub.add_parser("search", help="search the generated local text index")
    search.add_argument("query", help="query string")
    search.add_argument("--project", default=".", help="project path")
    search.add_argument("--limit", type=int, default=20, help="maximum results")

    sem = sub.add_parser("semantic-search", help="semantic search over the generated index using Ollama embeddings")
    sem.add_argument("query", help="query string")
    sem.add_argument("--project", default=".", help="project path")
    sem.add_argument("--limit", type=int, default=10, help="maximum results")

    prompt = sub.add_parser("prompt-template", help="generate a high-quality English prompt skeleton")
    prompt.add_argument("--project", default=".", help="project path")
    prompt.add_argument("--goal", required=True, help="task goal")
    prompt.add_argument("--file", action="append", default=[], help="relevant file; repeatable")
    prompt.add_argument("--observation", action="append", default=[], help="local finding; repeatable")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    base_config = load_config()
    log_file = configure_logging(base_config.config_dir.parent.parent / ".local" / "state" / "lai-dev-env" / "logs", args.verbose)
    runner = CommandRunner(dry_run=args.dry_run)

    try:
        if args.command == "install":
            config = _config_from_install_args(base_config, args)
            write_config(config)
            _install(runner, config, args)
        elif args.command == "configure":
            config = _config_from_configure_args(base_config, args)
            _configure(runner, config, args)
        elif args.command == "validate":
            _validate(runner, base_config, deep=False)
        elif args.command == "doctor":
            _validate(runner, base_config, deep=args.deep)
        elif args.command == "status":
            _status(runner, base_config)
        elif args.command == "update":
            _update(runner, base_config)
        elif args.command == "show-config":
            _show_config(base_config)
        elif args.command == "list-models":
            _list_models(runner, base_config)
        elif args.command == "usage-example":
            print_usage_examples()
        elif args.command == "index":
            stats = build_text_index(Path(args.project), max_file_bytes=args.max_file_bytes, chunk_lines=args.chunk_lines)
            ok(f"indexed {stats.files} files into {stats.chunks} chunks: {stats.path}")
        elif args.command == "search":
            _print_index_results(text_search(Path(args.project), args.query, limit=args.limit))
        elif args.command == "semantic-search":
            _print_index_results(semantic_search(base_config, Path(args.project), args.query, limit=args.limit), show_score=True)
        elif args.command == "prompt-template":
            print(
                generate_prompt(
                    Path(args.project).resolve(),
                    args.goal,
                    args.file,
                    args.observation,
                )
            )
        else:
            parser.print_help()
            return 2
    except RuntimeError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        print(f"Log file: {log_file}", file=sys.stderr)
        return 1
    return 0


def _config_from_install_args(config: AppConfig, args: argparse.Namespace) -> AppConfig:
    return AppConfig(
        config_dir=config.config_dir,
        ollama_host=config.ollama_host,
        code_model=config.code_model,
        general_model=config.general_model,
        fast_model=config.fast_model,
        embedding_model=config.embedding_model,
        shell_integration=not args.no_shell_integration,
        php_helpers=args.with_php,
    )


def _config_from_configure_args(config: AppConfig, args: argparse.Namespace) -> AppConfig:
    return AppConfig(
        config_dir=config.config_dir,
        ollama_host=args.ollama_host or config.ollama_host,
        code_model=args.code_model or config.code_model,
        general_model=args.general_model or config.general_model,
        fast_model=args.fast_model or config.fast_model,
        embedding_model=args.embedding_model or config.embedding_model,
        shell_integration=not args.no_shell_integration,
        php_helpers=args.with_php or config.php_helpers,
    )


def _install(runner: CommandRunner, config: AppConfig, args: argparse.Namespace) -> None:
    host = detect_host(runner)
    info(f"detected host: {host.pretty_name}, {host.ram_gb} GB RAM, {host.gpu_summary}")
    if not host.supported:
        warn(f"unsupported target: {host.support_reason}; continuing with best-effort Ubuntu/Debian commands")
    PackageInstaller(runner).install_system_packages(include_php=args.with_php)
    ollama = OllamaManager(runner, config)
    ollama.install()
    ollama.ensure_running()
    if not args.skip_models:
        ollama.pull_models(include_embedding=args.with_semantic)
    aider = AiderManager(runner, config)
    aider.install()
    _configure(runner, config, args)
    _validate(runner, config, deep=False)


def _configure(runner: CommandRunner, config: AppConfig, args: argparse.Namespace) -> None:
    write_config(config)
    AiderManager(runner, config).write_config()
    write_env_file(config)
    if config.shell_integration:
        shell = detect_host(runner).shell
        target = install_shell_block(config, shell)
        if target is None:
            warn(f"automatic shell integration skipped for shell: {shell}")
    ok("configuration complete")


def _validate(runner: CommandRunner, config: AppConfig, *, deep: bool) -> None:
    report = Validator(runner, config).validate(deep=deep)
    report.print()
    if not report.passed:
        raise RuntimeError("validation failed")


def _status(runner: CommandRunner, config: AppConfig) -> None:
    host = detect_host(runner)
    ollama = OllamaManager(runner, config).status()
    print(f"Host: {host.pretty_name}")
    print(f"Kernel: {host.kernel}")
    print(f"Architecture: {host.architecture}")
    print(f"RAM: {host.ram_gb} GB")
    print(f"GPU: {host.gpu_summary}")
    print(f"Shell: {host.shell}")
    print(f"Ollama installed: {ollama.installed}")
    print(f"Ollama running: {ollama.running}")
    print(f"Ollama version: {ollama.version or 'unknown'}")
    print(f"Models: {', '.join(ollama.models) if ollama.models else 'none detected'}")
    print(f"Aider installed: {runner.exists('aider')}")
    print(f"Config: {config.path}")


def _update(runner: CommandRunner, config: AppConfig) -> None:
    PackageInstaller(runner).install_system_packages(include_php=config.php_helpers)
    if runner.exists("pipx"):
        runner.run(["pipx", "upgrade", "aider-chat"], check=False)
    elif runner.exists("python3"):
        runner.run(["python3", "-m", "pip", "install", "--user", "--upgrade", "aider-chat"], check=False)
    OllamaManager(runner, config).pull_models()
    ok("update complete")


def _show_config(config: AppConfig) -> None:
    print(f"config_dir={config.config_dir}")
    print(f"config_file={config.path}")
    print(f"ollama_host={config.ollama_host}")
    print(f"code_model={config.code_model}")
    print(f"general_model={config.general_model}")
    print(f"fast_model={config.fast_model}")
    print(f"embedding_model={config.embedding_model}")
    print(f"aider_config={config.aider_config_path}")
    print(f"env_file={config.env_path}")
    print(f"shell_integration={config.shell_integration}")
    print(f"php_helpers={config.php_helpers}")


def _list_models(runner: CommandRunner, config: AppConfig) -> None:
    manager = OllamaManager(runner, config)
    installed = set(manager.list_models())
    print("Configured models:\n")
    for name, purpose, min_ram in manager.model_descriptions():
        marker = "installed" if name in installed else "missing"
        print(f"- {name} [{marker}, recommended RAM: {min_ram}+ GB]")
        print(f"  {purpose}")
    if installed:
        print("\nAll installed Ollama models:")
        for name in sorted(installed):
            print(f"- {name}")


def _print_index_results(results: list[dict[str, object]], *, show_score: bool = False) -> None:
    if not results:
        print("No matches.")
        return
    for item in results:
        score = f" score={item['score']}" if show_score and "score" in item else ""
        print(f"{item['path']}:{item['start_line']}-{item['end_line']}{score}")
        text = str(item["text"]).replace("\n", " ")
        print(f"  {text[:240]}")


if __name__ == "__main__":
    raise SystemExit(main())
