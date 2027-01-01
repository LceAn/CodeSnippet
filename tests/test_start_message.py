"""Run the portable example in an empty environment, without a network dependency."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "python/运行之初默认输出归属/StartMessage.py"


def load_example():
    spec = importlib.util.spec_from_file_location("startup", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class StartupTests(unittest.TestCase):
    def invoke(self, *args):
        return subprocess.run(
            [sys.executable, "-I", "-S", "-X", "utf8", str(SCRIPT), *args],
            capture_output=True, encoding="utf8", timeout=8,
        )

    def test_standalone_json_and_text(self):
        result = self.invoke("--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(data["update"], "disabled")
        self.assertEqual(data["name"], "StartMessage")
        self.assertEqual(result.stderr, "")
        self.assertNotIn("\x1b", result.stdout)
        plain = self.invoke()
        self.assertIn(data["version"], plain.stdout)
        self.assertNotIn("\x1b", plain.stdout)
        self.assertEqual(self.invoke("--unknown").returncode, 2)

    def test_import_is_silent_and_even_configured_repos_are_offline_by_default(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with patch("urllib.request.urlopen", side_effect=AssertionError("network")), \
                contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            m = load_example()
            self.assertEqual((stdout.getvalue(), stderr.getvalue()), ("", ""))
            m.ScriptConfig.REPO_OWNER = "demo"
            m.ScriptConfig.REPO_NAME = "hello"
            self.assertEqual(m.main(["--json"]), 0)
        self.assertEqual(json.loads(stdout.getvalue())["update"], "disabled")
        self.assertEqual(stderr.getvalue(), "")

    def test_checks_are_opt_in_bounded_and_machine_readable(self):
        m = load_example()
        with patch("urllib.request.urlopen", side_effect=AssertionError("network")):
            self.assertIsNone(m.ScriptConfig.get_latest_version())
            m.ScriptConfig.REPO_OWNER, m.ScriptConfig.REPO_NAME = "../bad", "x"
            self.assertIsNone(m.ScriptConfig.get_latest_version())
        m.ScriptConfig.REPO_OWNER, m.ScriptConfig.REPO_NAME = "sample", "example"
        m.ScriptConfig.LOCAL_VERSION = "v2.9.0"
        for response, expected in [
            (b'{"tag_name":"v2.10.0"}', "available"),
            (b'{"tag_name":"v2.9"}', "current"),
            (b'{"tag_name":"v2.9.0-rc1"}', "unknown"),
            (b'{"tag_name":"v2.8.0"}', "ahead"),
            (b'{"tag_name":22}', "unknown"),
            (b'[1]', "unknown"), (b'invalid', "unknown"),
            (b'{"tag_name":"v2.10\\nwarning"}', "unknown"),
            (b' ' * 65536 + b'{"tag_name":"v4"}', "unknown"),
        ]:
            with self.subTest(expected=expected), patch("urllib.request.urlopen", return_value=io.BytesIO(response)) as req:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    self.assertEqual(m.main(["--json", "--check-update"]), 0)
                self.assertEqual(json.loads(buf.getvalue())["update"], expected)
                req.assert_called_once_with("https://api.github.com/repos/sample/example/releases/latest", timeout=5)

    def test_network_failure_is_not_current_and_interrupt_is_distinct(self):
        m = load_example()
        m.ScriptConfig.REPO_OWNER, m.ScriptConfig.REPO_NAME = "sample", "example"
        with patch("urllib.request.urlopen", side_effect=TimeoutError("private failure details")):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(m.main(["--check-update", "--json"]), 0)
            self.assertEqual(json.loads(buf.getvalue())["update"], "unknown")
            self.assertNotIn("private", buf.getvalue())
        with patch("urllib.request.urlopen", side_effect=KeyboardInterrupt), \
                contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(m.main(["--check-update"]), 130)

    def test_color_respects_stream_and_no_color(self):
        m = load_example()
        with patch.object(m.sys.stdout, "isatty", return_value=True), patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertNotIn("\x1b", m.Colors.info("ok"))


if __name__ == "__main__":
    unittest.main()
