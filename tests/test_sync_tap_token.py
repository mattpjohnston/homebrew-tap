#!/usr/bin/env python3
"""Unit tests for scripts/sync-tap-token."""

from __future__ import annotations

import http.server
import json
import os
import pty
import select
import stat
import subprocess
import tempfile
import threading
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "sync-tap-token"


def make_fake_gh(bin_dir: Path, body: str) -> Path:
    gh = bin_dir / "gh"
    gh.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8")
    gh.chmod(gh.stat().st_mode | stat.S_IXUSR)
    return gh


def start_mock_api(status: int, payload: dict[str, object]) -> tuple[http.server.ThreadingHTTPServer, str, list[str]]:
    seen_auth: list[str] = []

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            seen_auth.append(self.headers.get("Authorization", ""))
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            return

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}/repos/mattpjohnston/homebrew-tap", seen_auth


def run_in_pty(args: list[str], env: dict[str, str], responses: list[bytes]) -> tuple[int, str]:
    master, slave = pty.openpty()
    proc = subprocess.Popen(
        [str(SCRIPT), *args],
        stdin=slave,
        stdout=slave,
        stderr=slave,
        env=env,
        start_new_session=True,
    )
    os.close(slave)
    output = bytearray()
    idx = 0
    deadline = time.monotonic() + 10.0
    try:
        while time.monotonic() < deadline:
            ready, _, _ = select.select([master], [], [], 0.1)
            if ready:
                try:
                    chunk = os.read(master, 4096)
                except OSError:
                    break
                if not chunk:
                    break
                output.extend(chunk)
                text = output.decode("utf-8", errors="replace")
                if idx == 0 and "Press 'o'" in text and len(responses) > 0:
                    os.write(master, responses[idx])
                    idx += 1
                elif idx == 1 and "input hidden" in text and len(responses) > 1:
                    os.write(master, responses[idx])
                    idx += 1
            elif proc.poll() is not None:
                break
        rc = proc.wait(timeout=5)
    finally:
        os.close(master)
    return rc, output.decode("utf-8", errors="replace")


class SyncTapTokenTests(unittest.TestCase):
    def test_help_and_invalid_args(self) -> None:
        res_help = subprocess.run([str(SCRIPT), "--help"], capture_output=True, text=True, check=False)
        self.assertEqual(res_help.returncode, 0)
        self.assertIn("sync-tap-token", res_help.stdout)
        self.assertIn("--skip-verify", res_help.stdout)

        res_bad_secret = subprocess.run(
            [str(SCRIPT), "--secret", "123BAD", "mattpjohnston/baro"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_bad_secret.returncode, 2)

        res_bad_repo = subprocess.run(
            [str(SCRIPT), "not-a-slug"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res_bad_repo.returncode, 2)

    def test_gh_secret_list_failure_exits_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp)
            make_fake_gh(
                bin_dir,
                'if [ "$1" = "auth" ]; then exit 0; fi\n'
                'echo "HTTP 404: Not Found" >&2\n'
                'exit 1\n',
            )
            env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
            res = subprocess.run(
                [str(SCRIPT), "mattpjohnston/baro"],
                capture_output=True,
                text=True,
                env=env,
                check=False,
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("failed to inspect secrets", res.stderr)

    def test_only_missing_and_bracketed_paste_sync(self) -> None:
        server, api_url, seen_auth = start_mock_api(200, {"permissions": {"push": True}})
        try:
            with tempfile.TemporaryDirectory() as tmp:
                bin_dir = Path(tmp)
                recorded = bin_dir / "recorded.txt"
                make_fake_gh(
                    bin_dir,
                    f'RECORDED="{recorded}"\n'
                    'if [ "$1" = "auth" ]; then exit 0; fi\n'
                    'if [ "$1" = "secret" ] && [ "$2" = "list" ]; then\n'
                    '  if [ "$4" = "mattpjohnston/pace" ]; then\n'
                    '    echo "HOMEBREW_TAP_TOKEN"\n'
                    '  fi\n'
                    '  exit 0\n'
                    'fi\n'
                    'if [ "$1" = "secret" ] && [ "$2" = "set" ]; then\n'
                    '  val="$(cat)"\n'
                    '  printf "%s=%s\\n" "$5" "$val" >> "$RECORDED"\n'
                    '  exit 0\n'
                    'fi\n'
                    'exit 1\n',
                )
                env = {
                    **os.environ,
                    "PATH": f"{bin_dir}:{os.environ['PATH']}",
                    "SYNC_TAP_TOKEN_API_URL": api_url,
                }
                token = "github_pat_fake_test_value_123"
                rc, out = run_in_pty(
                    ["--only-missing", "mattpjohnston/baro", "mattpjohnston/pace"],
                    env,
                    [b"\n", f"\x1b[200~{token}\x1b[201~\n".encode("utf-8")],
                )
                self.assertEqual(rc, 0, out)
                self.assertIn("Verified token against GitHub API.", out)
                self.assertNotIn(token, out)
                self.assertEqual(seen_auth, [f"Bearer {token}"])
                self.assertEqual(
                    recorded.read_text(encoding="utf-8").strip(),
                    f"mattpjohnston/baro={token}",
                )
        finally:
            server.shutdown()
            server.server_close()

    def test_api_401_rejects_without_setting_or_echo(self) -> None:
        server, api_url, _ = start_mock_api(401, {"message": "Bad credentials"})
        try:
            with tempfile.TemporaryDirectory() as tmp:
                bin_dir = Path(tmp)
                recorded = bin_dir / "recorded.txt"
                make_fake_gh(
                    bin_dir,
                    f'RECORDED="{recorded}"\n'
                    'if [ "$1" = "auth" ]; then exit 0; fi\n'
                    'if [ "$1" = "secret" ] && [ "$2" = "list" ]; then exit 0; fi\n'
                    'if [ "$1" = "secret" ] && [ "$2" = "set" ]; then echo "SET" >> "$RECORDED"; exit 0; fi\n'
                    'exit 1\n',
                )
                env = {
                    **os.environ,
                    "PATH": f"{bin_dir}:{os.environ['PATH']}",
                    "SYNC_TAP_TOKEN_API_URL": api_url,
                }
                token = "github_pat_rejected_401_value"
                rc, out = run_in_pty(
                    ["mattpjohnston/baro"],
                    env,
                    [b"\n", f"{token}\n".encode("utf-8")],
                )
                self.assertNotEqual(rc, 0)
                self.assertIn("HTTP 401", out)
                self.assertNotIn(token, out)
                self.assertFalse(recorded.exists())
        finally:
            server.shutdown()
            server.server_close()

    def test_api_push_false_rejects_without_setting(self) -> None:
        server, api_url, _ = start_mock_api(200, {"permissions": {"push": False}})
        try:
            with tempfile.TemporaryDirectory() as tmp:
                bin_dir = Path(tmp)
                recorded = bin_dir / "recorded.txt"
                make_fake_gh(
                    bin_dir,
                    f'RECORDED="{recorded}"\n'
                    'if [ "$1" = "auth" ]; then exit 0; fi\n'
                    'if [ "$1" = "secret" ] && [ "$2" = "list" ]; then exit 0; fi\n'
                    'if [ "$1" = "secret" ] && [ "$2" = "set" ]; then echo "SET" >> "$RECORDED"; exit 0; fi\n'
                    'exit 1\n',
                )
                env = {
                    **os.environ,
                    "PATH": f"{bin_dir}:{os.environ['PATH']}",
                    "SYNC_TAP_TOKEN_API_URL": api_url,
                }
                token = "github_pat_readonly_value"
                rc, out = run_in_pty(
                    ["mattpjohnston/baro"],
                    env,
                    [b"\n", f"{token}\n".encode("utf-8")],
                )
                self.assertNotEqual(rc, 0)
                self.assertIn("does not have push permission", out)
                self.assertNotIn(token, out)
                self.assertFalse(recorded.exists())
        finally:
            server.shutdown()
            server.server_close()

    def test_skip_verify_bypasses_api_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp)
            recorded = bin_dir / "recorded.txt"
            make_fake_gh(
                bin_dir,
                f'RECORDED="{recorded}"\n'
                'if [ "$1" = "auth" ]; then exit 0; fi\n'
                'if [ "$1" = "secret" ] && [ "$2" = "list" ]; then exit 0; fi\n'
                'if [ "$1" = "secret" ] && [ "$2" = "set" ]; then\n'
                '  val="$(cat)"\n'
                '  printf "%s=%s\\n" "$5" "$val" >> "$RECORDED"\n'
                '  exit 0\n'
                'fi\n'
                'exit 1\n',
            )
            env = {
                **os.environ,
                "PATH": f"{bin_dir}:{os.environ['PATH']}",
                "SYNC_TAP_TOKEN_API_URL": "http://127.0.0.1:1/unreachable",
            }
            token = "github_pat_skip_verify_value"
            rc, out = run_in_pty(
                ["--skip-verify", "mattpjohnston/baro"],
                env,
                [b"\n", f"{token}\n".encode("utf-8")],
            )
            self.assertEqual(rc, 0, out)
            self.assertNotIn(token, out)
            self.assertEqual(
                recorded.read_text(encoding="utf-8").strip(),
                f"mattpjohnston/baro={token}",
            )

    def test_whitespace_token_rejected_without_echo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp)
            make_fake_gh(
                bin_dir,
                'if [ "$1" = "auth" ]; then exit 0; fi\n'
                'if [ "$1" = "secret" ] && [ "$2" = "list" ]; then exit 0; fi\n'
                'exit 1\n',
            )
            env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"}
            bad_token = "github_pat_bad value"
            rc, out = run_in_pty(
                ["mattpjohnston/baro"],
                env,
                [b"\n", f"{bad_token}\n".encode("utf-8")],
            )
            self.assertNotEqual(rc, 0)
            self.assertIn("whitespace or non-printable", out)
            self.assertNotIn(bad_token, out)


if __name__ == "__main__":
    unittest.main()
