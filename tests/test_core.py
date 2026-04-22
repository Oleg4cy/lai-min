from __future__ import annotations

import tempfile
import unittest
import os
from pathlib import Path

from lai_dev_env.config import AppConfig, load_config, write_config
from lai_dev_env.shell import _remove_managed_block
from lai_dev_env.workflows import generate_prompt


class ConfigTests(unittest.TestCase):
    def test_write_and_load_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            config = AppConfig(
                config_dir=Path(tmp),
                ollama_host="http://127.0.0.1:11434",
                code_model="code-model",
                general_model="general-model",
                fast_model="fast-model",
                embedding_model="embedding-model",
                shell_integration=False,
                php_helpers=True,
            )
            write_config(config)
            previous = os.environ.get("LAI_DEV_CONFIG_DIR")
            os.environ["LAI_DEV_CONFIG_DIR"] = tmp
            try:
                loaded = load_config()
            finally:
                if previous is None:
                    os.environ.pop("LAI_DEV_CONFIG_DIR", None)
                else:
                    os.environ["LAI_DEV_CONFIG_DIR"] = previous
            self.assertEqual(loaded.ollama_host, config.ollama_host)


class ShellTests(unittest.TestCase):
    def test_remove_managed_block_preserves_user_content(self) -> None:
        text = "\n".join(
            [
                "export PATH=$HOME/bin:$PATH",
                "# >>> lai-dev-env >>>",
                ". ~/.config/lai-dev-env/env.sh",
                "# <<< lai-dev-env <<<",
                "alias ll='ls -la'",
            ]
        )
        cleaned = _remove_managed_block(text)
        self.assertIn("export PATH", cleaned)
        self.assertIn("alias ll", cleaned)
        self.assertNotIn("lai-dev-env", cleaned)


class PromptTests(unittest.TestCase):
    def test_generate_prompt_includes_findings(self) -> None:
        prompt = generate_prompt(
            Path("/repo"),
            "Find payment flow",
            ["app/Billing/InvoiceService.php"],
            ["markPaid updates status"],
        )
        self.assertIn("Find payment flow", prompt)
        self.assertIn("app/Billing/InvoiceService.php", prompt)
        self.assertIn("markPaid updates status", prompt)


if __name__ == "__main__":
    unittest.main()
