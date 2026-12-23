#!/usr/bin/env python3
"""Unit and integration tests for scripts/update-tap.py."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "scripts" / "update-tap.py"


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )


def make_cask(package: str, version: str, sha: str = "a" * 64) -> str:
    return (
        f'cask "{package}" do\n'
        f'  version "{version}"\n'
        f'  sha256 "{sha}"\n'
        f'  url "https://github.com/mattpjohnston/{package}/releases/download/v#{{version}}/{package}-v#{{version}}.dmg"\n'
        f'  app "{package.capitalize()}.app"\n'
        f"end\n"
    )


def make_formula(package: str, version: str, sha: str = "b" * 64) -> str:
    return (
        f"class {package.capitalize()} < Formula\n"
        f'  desc "Test formula"\n'
        f'  homepage "https://github.com/mattpjohnston/{package}"\n'
        f'  url "https://github.com/mattpjohnston/{package}/releases/download/v{version}/{package}-v{version}.tar.gz"\n'
        f'  sha256 "{sha}"\n'
        f'  def install\n'
        f'    bin.install "{package}"\n'
        f"  end\n"
        f"end\n"
    )


def write_staged(
    staged_dir: Path, *, package: str, cask: str | None = None, formula: str | None = None
) -> None:
    if cask is not None:
        cask_dir = staged_dir / "Casks"
        cask_dir.mkdir(parents=True, exist_ok=True)
        (cask_dir / f"{package}.rb").write_text(cask, encoding="utf-8")
    if formula is not None:
        formula_dir = staged_dir / "Formula"
        formula_dir.mkdir(parents=True, exist_ok=True)
        (formula_dir / f"{package}.rb").write_text(formula, encoding="utf-8")


def init_remote_and_clone(root: Path, branch: str = "main") -> tuple[Path, Path]:
    remote = root / "remote.git"
    remote.mkdir()
    git(remote, "init", "--bare", "-b", branch)

    seed = root / "seed"
    git(root, "clone", str(remote), str(seed))
    git(seed, "config", "user.name", "Test")
    git(seed, "config", "user.email", "test@example.com")
    (seed / "README.md").write_text("# test tap\n", encoding="utf-8")
    git(seed, "add", "README.md")
    git(seed, "commit", "-m", "Initial commit")
    git(seed, "push", "-u", "origin", branch)

    work = root / "work"
    git(root, "clone", str(remote), str(work))
    return remote, work


def run_updater(
    *,
    package: str,
    tag: str,
    staged_dir: Path,
    tap_repo: Path,
    extra_args: list[str] | None = None,
    skip_ruby_check: bool = True,
) -> subprocess.CompletedProcess[str]:
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--package",
        package,
        "--tag",
        tag,
        "--staged-dir",
        str(staged_dir),
        "--tap-repo",
        str(tap_repo),
    ]
    if skip_ruby_check:
        cmd.append("--skip-ruby-check")
    if extra_args:
        cmd.extend(extra_args)
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def commit_count(repo: Path) -> int:
    return int(git(repo, "rev-list", "--count", "HEAD").stdout.strip())


class UpdateTapTests(unittest.TestCase):
    def test_fresh_add_formula_and_cask(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            remote, work = init_remote_and_clone(root)
            staged = root / "staged"
            write_staged(
                staged,
                package="baro",
                cask=make_cask("baro", "0.1.0-alpha.5"),
                formula=make_formula("baro", "0.1.0-alpha.5"),
            )
            res = run_updater(
                package="baro", tag="v0.1.0-alpha.5", staged_dir=staged, tap_repo=work
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(commit_count(work), 2)
            self.assertEqual(
                git(work, "log", "-1", "--pretty=%s").stdout.strip(),
                "Update baro to v0.1.0-alpha.5",
            )
            verify = root / "verify"
            git(root, "clone", str(remote), str(verify))
            self.assertTrue((verify / "Casks" / "baro.rb").is_file())
            self.assertTrue((verify / "Formula" / "baro.rb").is_file())

    def test_semver_progression_alpha_to_stable_to_minor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            for idx, ver in enumerate(
                ("0.1.0-alpha.2", "0.1.0-alpha.10", "0.1.0-beta.1", "0.1.0", "0.2.0"),
                start=1,
            ):
                staged = root / f"staged-{idx}"
                write_staged(
                    staged,
                    package="baro",
                    cask=make_cask("baro", ver),
                    formula=make_formula("baro", ver),
                )
                res = run_updater(
                    package="baro", tag=f"v{ver}", staged_dir=staged, tap_repo=work
                )
                self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(commit_count(work), 6)
            self.assertIn(
                'version "0.2.0"',
                (work / "Casks" / "baro.rb").read_text(encoding="utf-8"),
            )

    def test_downgrade_rejected_for_cask_and_formula(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            s1 = root / "s1"
            write_staged(s1, package="baro", cask=make_cask("baro", "0.2.0"))
            self.assertEqual(
                run_updater(package="baro", tag="v0.2.0", staged_dir=s1, tap_repo=work).returncode,
                0,
            )
            s2 = root / "s2"
            write_staged(s2, package="baro", cask=make_cask("baro", "0.1.9"))
            res_cask = run_updater(package="baro", tag="v0.1.9", staged_dir=s2, tap_repo=work)
            self.assertEqual(res_cask.returncode, 0, res_cask.stderr)
            self.assertIn("refusing downgrade", res_cask.stdout)
            self.assertEqual(commit_count(work), 2)

            s3 = root / "s3"
            write_staged(s3, package="oap", formula=make_formula("oap", "0.5.0"))
            self.assertEqual(
                run_updater(package="oap", tag="v0.5.0", staged_dir=s3, tap_repo=work).returncode,
                0,
            )
            s4 = root / "s4"
            write_staged(s4, package="oap", formula=make_formula("oap", "0.4.9"))
            res_formula = run_updater(package="oap", tag="v0.4.9", staged_dir=s4, tap_repo=work)
            self.assertEqual(res_formula.returncode, 0, res_formula.stderr)
            self.assertIn("refusing downgrade", res_formula.stdout)
            self.assertEqual(commit_count(work), 3)

    def test_prerelease_rejected_when_stable_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            s1 = root / "s1"
            write_staged(s1, package="baro", formula=make_formula("baro", "0.1.0"))
            self.assertEqual(
                run_updater(package="baro", tag="v0.1.0", staged_dir=s1, tap_repo=work).returncode,
                0,
            )
            s2 = root / "s2"
            write_staged(s2, package="baro", cask=make_cask("baro", "0.2.0-alpha.1"))
            res = run_updater(
                package="baro", tag="v0.2.0-alpha.1", staged_dir=s2, tap_repo=work
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("refusing prerelease", res.stdout)
            self.assertEqual(commit_count(work), 2)

    def test_stable_only_rejects_prerelease_tag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            staged = root / "staged"
            write_staged(staged, package="pace", formula=make_formula("pace", "1.5.1-rc.1"))
            res = run_updater(
                package="pace",
                tag="v1.5.1-rc.1",
                staged_dir=staged,
                tap_repo=work,
                extra_args=["--stable-only"],
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("--stable-only", res.stderr)
            self.assertEqual(commit_count(work), 1)

    def test_staged_version_mismatch_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            s1 = root / "s1"
            write_staged(s1, package="pace", cask=make_cask("pace", "1.5.1-rc.1"))
            res = run_updater(
                package="pace",
                tag="v1.6.0",
                staged_dir=s1,
                tap_repo=work,
                extra_args=["--stable-only"],
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("contains version", res.stderr)

            s2 = root / "s2"
            mixed_formula = (
                'class Oap < Formula\n'
                '  url "https://github.com/mattpjohnston/oap/releases/download/v0.5.0/oap_arm64.tar.gz"\n'
                '  url "https://github.com/mattpjohnston/oap/releases/download/v0.4.0/oap_amd64.tar.gz"\n'
                'end\n'
            )
            write_staged(s2, package="oap", formula=mixed_formula)
            res2 = run_updater(
                package="oap", tag="v0.5.0", staged_dir=s2, tap_repo=work
            )
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("0.4.0", res2.stderr)

            s3 = root / "s3"
            multi_ver_cask = (
                'cask "baro" do\n'
                '  version "0.2.0"\n'
                '  version "0.1.0"\n'
                'end\n'
            )
            write_staged(s3, package="baro", cask=multi_ver_cask)
            res3 = run_updater(
                package="baro", tag="v0.2.0", staged_dir=s3, tap_repo=work
            )
            self.assertNotEqual(res3.returncode, 0)
            self.assertIn("0.1.0", res3.stderr)
            self.assertEqual(commit_count(work), 1)

    def test_comments_ignored_and_missing_cask_version_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            (work / "Formula").mkdir()
            (work / "Formula" / "oap.rb").write_text(
                '# url "https://github.com/mattpjohnston/oap/releases/download/v9.9.9/oap.tar.gz"\n'
                + make_formula("oap", "0.4.0"),
                encoding="utf-8",
            )
            git(work, "add", "Formula/oap.rb")
            git(work, "config", "user.name", "Test")
            git(work, "config", "user.email", "test@example.com")
            git(work, "commit", "-m", "Seed oap 0.4.0")
            git(work, "push", "origin", "main")

            s1 = root / "s1"
            write_staged(s1, package="oap", formula=make_formula("oap", "0.5.0"))
            res = run_updater(package="oap", tag="v0.5.0", staged_dir=s1, tap_repo=work)
            self.assertEqual(res.returncode, 0, res.stderr)

            s2 = root / "s2"
            write_staged(s2, package="baro", cask='cask "baro" do\n  app "Baro.app"\nend\n')
            res2 = run_updater(package="baro", tag="v0.1.0", staged_dir=s2, tap_repo=work)
            self.assertNotEqual(res2.returncode, 0)
            self.assertIn("missing an explicit version stanza", res2.stderr)

    def test_idempotent_noop_and_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            staged = root / "staged"
            write_staged(staged, package="oap", formula=make_formula("oap", "0.5.0"))

            dry1 = run_updater(
                package="oap",
                tag="v0.5.0",
                staged_dir=staged,
                tap_repo=work,
                extra_args=["--dry-run"],
            )
            self.assertEqual(dry1.returncode, 0, dry1.stderr)
            self.assertIn("Dry run:", dry1.stdout)
            self.assertFalse((work / "Formula").exists())

            res1 = run_updater(package="oap", tag="v0.5.0", staged_dir=staged, tap_repo=work)
            self.assertEqual(res1.returncode, 0, res1.stderr)
            res2 = run_updater(package="oap", tag="v0.5.0", staged_dir=staged, tap_repo=work)
            self.assertEqual(res2.returncode, 0, res2.stderr)
            self.assertIn("already up to date", res2.stdout)

            dry2 = run_updater(
                package="oap",
                tag="v0.5.0",
                staged_dir=staged,
                tap_repo=work,
                extra_args=["--dry-run"],
            )
            self.assertEqual(dry2.returncode, 0, dry2.stderr)
            self.assertIn("already up to date", dry2.stdout)
            self.assertEqual(commit_count(work), 2)

    def test_concurrent_push_from_other_package_retries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            remote, work = init_remote_and_clone(root)
            other = root / "other"
            git(root, "clone", str(remote), str(other))
            git(other, "config", "user.name", "Other")
            git(other, "config", "user.email", "other@example.com")
            (other / "Formula").mkdir()
            (other / "Formula" / "other.rb").write_text(
                make_formula("other", "1.0.0"), encoding="utf-8"
            )
            git(other, "add", "Formula/other.rb")
            git(other, "commit", "-m", "Update other to v1.0.0")
            git(other, "push", "origin", "main")

            staged = root / "staged"
            write_staged(staged, package="baro", formula=make_formula("baro", "0.1.0"))
            res = run_updater(package="baro", tag="v0.1.0", staged_dir=staged, tap_repo=work)
            self.assertEqual(res.returncode, 0, res.stderr)

            verify = root / "verify"
            git(root, "clone", str(remote), str(verify))
            self.assertTrue((verify / "Formula" / "other.rb").is_file())
            self.assertTrue((verify / "Formula" / "baro.rb").is_file())
            self.assertEqual(commit_count(verify), 3)

    def test_concurrent_push_same_package_newer_version_skips(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            remote, work = init_remote_and_clone(root)
            other = root / "other"
            git(root, "clone", str(remote), str(other))
            git(other, "config", "user.name", "Other")
            git(other, "config", "user.email", "other@example.com")
            (other / "Casks").mkdir()
            (other / "Casks" / "baro.rb").write_text(
                make_cask("baro", "0.3.0"), encoding="utf-8"
            )
            git(other, "add", "Casks/baro.rb")
            git(other, "commit", "-m", "Update baro to v0.3.0")
            git(other, "push", "origin", "main")

            staged = root / "staged"
            write_staged(staged, package="baro", cask=make_cask("baro", "0.2.0"))
            res = run_updater(package="baro", tag="v0.2.0", staged_dir=staged, tap_repo=work)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("refusing downgrade", res.stdout)

            verify = root / "verify"
            git(root, "clone", str(remote), str(verify))
            self.assertIn(
                'version "0.3.0"',
                (verify / "Casks" / "baro.rb").read_text(encoding="utf-8"),
            )
            self.assertEqual(commit_count(verify), 2)

    def test_single_branch_shallow_clone_retry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            remote, _ = init_remote_and_clone(root, branch="trunk")
            shallow = root / "shallow"
            git(root, "clone", "--depth=1", "--single-branch", f"file://{remote}", str(shallow))

            other = root / "other"
            git(root, "clone", str(remote), str(other))
            git(other, "config", "user.name", "Other")
            git(other, "config", "user.email", "other@example.com")
            (other / "Formula").mkdir()
            (other / "Formula" / "other.rb").write_text(
                make_formula("other", "1.0.0"), encoding="utf-8"
            )
            git(other, "add", "Formula/other.rb")
            git(other, "commit", "-m", "Update other to v1.0.0")
            git(other, "push", "origin", "trunk")

            staged = root / "staged"
            write_staged(staged, package="baro", formula=make_formula("baro", "0.1.0"))
            res = run_updater(
                package="baro",
                tag="v0.1.0",
                staged_dir=staged,
                tap_repo=shallow,
                extra_args=["--branch", "trunk"],
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            verify = root / "verify"
            git(root, "clone", str(remote), str(verify))
            self.assertTrue((verify / "Formula" / "baro.rb").is_file())
            self.assertTrue((verify / "Formula" / "other.rb").is_file())

    def test_symlinks_dirty_worktree_unpushed_commits_and_invalid_flags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            staged = root / "staged"
            write_staged(staged, package="baro", formula=make_formula("baro", "0.1.0"))

            # Dangling symlink in tap_repo must be rejected before copyfile.
            outside = root / "outside.rb"
            (work / "Formula").mkdir()
            (work / "Formula" / "baro.rb").symlink_to(outside)
            res_sym = run_updater(
                package="baro", tag="v0.1.0", staged_dir=staged, tap_repo=work
            )
            self.assertNotEqual(res_sym.returncode, 0)
            self.assertIn("must not be a symlink", res_sym.stderr)
            self.assertFalse(outside.exists())
            (work / "Formula" / "baro.rb").unlink()
            (work / "Formula").rmdir()

            # Symlinked Formula directory in tap_repo must be rejected.
            outside_dir = root / "outside_dir"
            outside_dir.mkdir()
            (work / "Formula").symlink_to(outside_dir)
            res_dir = run_updater(
                package="baro", tag="v0.1.0", staged_dir=staged, tap_repo=work
            )
            self.assertNotEqual(res_dir.returncode, 0)
            self.assertIn("must not be a symlink", res_dir.stderr)
            (work / "Formula").unlink()

            # Dirty worktree rejected.
            (work / "dirty.txt").write_text("x", encoding="utf-8")
            res_dirty = run_updater(
                package="baro", tag="v0.1.0", staged_dir=staged, tap_repo=work
            )
            self.assertNotEqual(res_dirty.returncode, 0)
            self.assertIn("uncommitted changes", res_dirty.stderr)
            (work / "dirty.txt").unlink()

            # Unpushed commit rejected.
            git(work, "config", "user.name", "Test")
            git(work, "config", "user.email", "test@example.com")
            (work / "local.txt").write_text("local", encoding="utf-8")
            git(work, "add", "local.txt")
            git(work, "commit", "-m", "Unpushed")
            res_unpushed = run_updater(
                package="baro", tag="v0.1.0", staged_dir=staged, tap_repo=work
            )
            self.assertNotEqual(res_unpushed.returncode, 0)
            self.assertIn("unpushed commit", res_unpushed.stderr)
            git(work, "reset", "--hard", "origin/main")

            # Invalid branch, leading-zero prerelease, max-retries 0, extra staged file.
            self.assertNotEqual(
                run_updater(
                    package="baro",
                    tag="v0.1.0",
                    staged_dir=staged,
                    tap_repo=work,
                    extra_args=["--branch", "--force"],
                ).returncode,
                0,
            )
            self.assertNotEqual(
                run_updater(
                    package="baro",
                    tag="v0.1.0-01",
                    staged_dir=staged,
                    tap_repo=work,
                ).returncode,
                0,
            )
            self.assertEqual(
                run_updater(
                    package="baro",
                    tag="v0.1.0",
                    staged_dir=staged,
                    tap_repo=work,
                    extra_args=["--max-retries", "0"],
                ).returncode,
                2,
            )
            staged_extra = root / "staged-extra"
            write_staged(staged_extra, package="baro", formula=make_formula("baro", "0.1.0"))
            (staged_extra / "README.md").write_text("bad", encoding="utf-8")
            self.assertNotEqual(
                run_updater(
                    package="baro", tag="v0.1.0", staged_dir=staged_extra, tap_repo=work
                ).returncode,
                0,
            )
            self.assertEqual(commit_count(work), 1)

    @unittest.skipUnless(shutil.which("ruby"), "ruby not installed locally")
    def test_broken_ruby_syntax_rejected_and_valid_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, work = init_remote_and_clone(root)
            bad = root / "bad"
            write_staged(
                bad,
                package="baro",
                formula=make_formula("baro", "0.1.0") + "\ndef broken(\n",
            )
            res_bad = run_updater(
                package="baro",
                tag="v0.1.0",
                staged_dir=bad,
                tap_repo=work,
                skip_ruby_check=False,
            )
            self.assertNotEqual(res_bad.returncode, 0)
            self.assertIn("ruby syntax check failed", res_bad.stderr)

            good = root / "good"
            write_staged(good, package="baro", formula=make_formula("baro", "0.1.0"))
            res_good = run_updater(
                package="baro",
                tag="v0.1.0",
                staged_dir=good,
                tap_repo=work,
                skip_ruby_check=False,
            )
            self.assertEqual(res_good.returncode, 0, res_good.stderr)


if __name__ == "__main__":
    unittest.main()
