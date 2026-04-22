"""Repository indexing and optional semantic search."""

from __future__ import annotations

import json
import math
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .config import AppConfig

DEFAULT_EXCLUDES = {
    ".git",
    ".hg",
    ".svn",
    "node_modules",
    "vendor",
    ".venv",
    "venv",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    "dist",
    "build",
}

TEXT_EXTENSIONS = {
    ".py",
    ".php",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".rb",
    ".c",
    ".h",
    ".cpp",
    ".hpp",
    ".cs",
    ".sh",
    ".sql",
    ".md",
    ".txt",
    ".yaml",
    ".yml",
    ".json",
    ".toml",
    ".ini",
    ".env",
}


@dataclass(frozen=True)
class IndexStats:
    files: int
    chunks: int
    path: Path


def index_path(project: Path) -> Path:
    return project / ".lai-dev" / "index" / "text-index.jsonl"


def build_text_index(project: Path, *, max_file_bytes: int = 500_000, chunk_lines: int = 80) -> IndexStats:
    project = project.resolve()
    target = index_path(project)
    target.parent.mkdir(parents=True, exist_ok=True)
    files = 0
    chunks = 0
    with target.open("w", encoding="utf-8") as out:
        for path in _iter_text_files(project, max_file_bytes=max_file_bytes):
            files += 1
            rel = path.relative_to(project).as_posix()
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
            for start in range(0, len(lines), chunk_lines):
                block = "\n".join(lines[start : start + chunk_lines]).strip()
                if not block:
                    continue
                chunks += 1
                out.write(
                    json.dumps(
                        {
                            "path": rel,
                            "start_line": start + 1,
                            "end_line": min(start + chunk_lines, len(lines)),
                            "text": block,
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
    return IndexStats(files=files, chunks=chunks, path=target)


def text_search(project: Path, query: str, *, limit: int = 20) -> list[dict[str, object]]:
    terms = [term.lower() for term in re.findall(r"\w+", query)]
    results: list[tuple[int, dict[str, object]]] = []
    for item in _read_index(project):
        haystack = str(item["text"]).lower()
        score = sum(haystack.count(term) for term in terms)
        if score:
            results.append((score, item))
    results.sort(key=lambda pair: pair[0], reverse=True)
    return [item for _, item in results[:limit]]


def semantic_search(config: AppConfig, project: Path, query: str, *, limit: int = 10) -> list[dict[str, object]]:
    query_vector = _embed(config, query)
    scored: list[tuple[float, dict[str, object]]] = []
    for item in _read_index(project):
        vector = _embed(config, str(item["text"])[:4000])
        scored.append((_cosine(query_vector, vector), item))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [dict(item, score=round(score, 4)) for score, item in scored[:limit]]


def _iter_text_files(project: Path, *, max_file_bytes: int) -> Iterable[Path]:
    for path in project.rglob("*"):
        if not path.is_file():
            continue
        parts = set(path.relative_to(project).parts)
        if parts & DEFAULT_EXCLUDES:
            continue
        if path.suffix not in TEXT_EXTENSIONS and path.name not in {"Dockerfile", "Makefile"}:
            continue
        try:
            if path.stat().st_size > max_file_bytes:
                continue
        except OSError:
            continue
        yield path


def _read_index(project: Path) -> Iterable[dict[str, object]]:
    path = index_path(project.resolve())
    if not path.exists():
        raise RuntimeError(f"index not found: {path}. Run: lai-dev index --project {project}")
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def _embed(config: AppConfig, text: str) -> list[float]:
    payload = json.dumps({"model": config.embedding_model, "input": text}).encode("utf-8")
    request = urllib.request.Request(
        f"{config.ollama_host}/api/embed",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Ollama embedding request failed: {exc}") from exc
    embeddings = data.get("embeddings")
    if not embeddings:
        raise RuntimeError("Ollama embedding response did not include embeddings")
    return [float(value) for value in embeddings[0]]


def _cosine(left: list[float], right: list[float]) -> float:
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)
