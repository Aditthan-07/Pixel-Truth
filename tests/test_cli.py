import unittest
import subprocess
import sys
import json
import os

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _run_cli(*cli_args):
    return subprocess.run(
        [sys.executable, os.path.join(REPO_ROOT, "cli.py"), *cli_args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


class TestPixelTruthCLI(unittest.TestCase):
    def test_cli_help(self):
        result = _run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("PixelTruth CLI", result.stdout)
        self.assertIn("--json", result.stdout)
        self.assertIn("--output", result.stdout)

    def test_cli_missing_file_text_mode(self):
        result = _run_cli("nonexistent_image_12345.jpg")
        self.assertEqual(result.returncode, 1)
        self.assertIn("[ERROR] File not found", result.stderr)

    def test_cli_missing_file_json_mode(self):
        result = _run_cli("nonexistent_image_12345.jpg", "--json")
        self.assertEqual(result.returncode, 1)
        data = json.loads(result.stderr.strip())
        self.assertIn("error", data)
        self.assertIn("File not found", data["error"])

    def test_cli_batch_missing_directory(self):
        result = _run_cli("--batch", "nonexistent_dir_xyz")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Directory not found", result.stderr)

    def test_cli_no_args_shows_help(self):
        result = _run_cli()
        self.assertEqual(result.returncode, 1)
        self.assertIn("usage: cli.py", result.stderr)

if __name__ == '__main__':
    unittest.main()
