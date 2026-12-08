"""Offline checks for the same settings used by the HTTP notebook and SDK examples."""
import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import httpx

ROOT = Path(__file__).resolve().parents[1]
SETUP = (ROOT / "notebook" / "settings.py").read_text(encoding="utf-8")


class SettingsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        old_cwd = Path.cwd()
        self.addCleanup(os.chdir, old_cwd)
        os.chdir(self.tmp.name)

    def run_settings(self, dotenv="", *, shell=None):
        Path(".env").write_text("GIGACHAT_MODEL=classic-test\n" + dotenv, encoding="utf-8")
        namespace = {}
        with contextlib.redirect_stdout(io.StringIO()) as output, \
                patch.dict(os.environ, shell or {}, clear=True), \
                patch.object(httpx, "post", side_effect=AssertionError("Network used when loading settings")):
            exec(compile(SETUP, "settings.py", "exec"), namespace)
        return namespace, output.getvalue()

    def test_classic_reads_sdk_names_and_preserves_url_path(self):
        namespace, _ = self.run_settings(
            "GIGACHAT_BASE_URL=https://example.org/api/v1/\n"
            "GIGACHAT_MODEL=from-file\n",
            shell={"GIGACHAT_MODEL": "from-environment"},
        )
        self.assertEqual(namespace["CLASSIC_V1"], "https://example.org/api/v1")
        self.assertEqual(namespace["CLASSIC_V2"], "https://example.org/api/v2")
        self.assertEqual(namespace["CLASSIC_MODEL"], "from-environment")

    def test_studio_never_falls_back_to_shell_openai_key(self):
        namespace, output = self.run_settings(shell={"OPENAI_API_KEY": "other-provider"})
        with self.assertRaisesRegex(ValueError, r"OPENAI_API_KEY.*\.env"):
            namespace["studio_key"]()
        self.assertNotIn("other-provider", output)

    def test_studio_reads_its_pair_from_the_project_file(self):
        namespace, output = self.run_settings(
            "OPENAI_API_KEY=studio-test-key\nOPENAI_BASE_URL=https://api.aistudio.giga.chat/v1/\n",
            shell={"OPENAI_API_KEY": "other-provider", "OPENAI_BASE_URL": "https://example.org/v1"},
        )
        self.assertEqual(namespace["STUDIO"], "https://api.aistudio.giga.chat/v1")
        self.assertEqual(namespace["studio_key"](), "studio-test-key")
        self.assertNotIn("studio-test-key", output)

    def test_studio_rejects_foreign_base_url(self):
        namespace, _ = self.run_settings(
            "OPENAI_API_KEY=studio-test-key\nOPENAI_BASE_URL=https://example.org/v1\n",
        )
        with self.assertRaisesRegex(ValueError, r"только на https://api\.aistudio"):
            namespace["studio_key"]()


    def test_classic_refuses_cleartext_url(self):
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            self.run_settings("GIGACHAT_AUTH_URL=http://localhost/oauth\n")

    def test_classic_refuses_disabling_sdk_verification(self):
        with self.assertRaisesRegex(ValueError, "проверку TLS"):
            self.run_settings("GIGACHAT_VERIFY_SSL_CERTS=false\n")
