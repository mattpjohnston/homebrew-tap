#!/usr/bin/env python3
"""Validate and publish rendered Homebrew Formula/Cask files to homebrew-tap."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

PACKAGE_RE = re.compile(r"\A[a-z0-9][a-z0-9_-]*\Z")
TAG_RE = re.compile(
    r"\Av(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z.-]+)?\Z"
)
SEMVER_RE = re.compile(
    r"\A(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-(?P<pre>[0-9A-Za-z.-]+))?\Z"
)
VERSION_LINE_RE = re.compile(r'^\s*version\s+"([^"]+)"')
RELEASE_URL_VERSION_RE = re.compile(
    r"releases/download/v([0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?)/"
)
ALLOWED_SUBDIRS = ("Formula", "Casks")
BOT_NAME = "github-actions[bot]"
BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"


def parse_semver(
    version: str,
) -> tuple[tuple[int, int, int], tuple[int, tuple[tuple[int, int | str], ...]]]:
    match = SEMVER_RE.match(version)
    if not match:
        raise ValueError(f"invalid semver version {version!r}")
    core = (int(match.group(1)), int(match.group(2)), int(match.group(3)))
    pre = match.group("pre")
    if pre is None:
        return (core, (1, ()))
    segments = pre.split(".")
    if any(not seg for seg in segments):
        raise ValueError(f"invalid prerelease identifier in version {version!r}")
    parsed_pre: list[tuple[int, int | str]] = []
    for seg in segments:
        if seg.isdigit():
            if len(seg) > 1 and seg.startswith("0"):
                raise ValueError(
                    f"leading zero in numeric prerelease identifier {seg!r} of version {version!r}"
                )
            parsed_pre.append((0, int(seg)))
        else:
            parsed_pre.append((1, seg))
    return (core, (0, tuple(parsed_pre)))


def validate_package(package: str) -> str:
    if not PACKAGE_RE.match(package):
        raise ValueError(
            f"invalid package name {package!r} (expected lowercase alphanumeric, '_', or '-')"
        )
    return package


def validate_tag(tag: str, *, stable_only: bool) -> str:
    if not TAG_RE.match(tag):
        raise ValueError(f"invalid release tag {tag!r} (expected vX.Y.Z or vX.Y.Z-pre)")
    version = tag[1:]
    parse_semver(version)
    if stable_only and "-" in version:
        raise ValueError(f"prerelease tag {tag!r} rejected by --stable-only")
    return version


def validate_branch(branch: str, tap_repo: Path) -> str:
    if not branch or branch.startswith("-") or any(ch.isspace() for ch in branch):
        raise ValueError(f"invalid branch name {branch!r}")
    proc = run_git(tap_repo, ["check-ref-format", "--branch", branch], check=False)
    if proc.returncode != 0:
        raise ValueError(f"invalid git branch name {branch!r}")
    return branch


def collect_staged_files(staged_dir: Path, package: str) -> list[tuple[str, Path]]:
    if staged_dir.is_symlink() or not staged_dir.is_dir():
        raise ValueError(
            f"staged directory {staged_dir} does not exist or is not a real directory"
        )

    expected_name = f"{package}.rb"
    found: list[tuple[str, Path]] = []

    for entry in sorted(staged_dir.iterdir()):
        if entry.is_symlink():
            raise ValueError(f"symlinks are not allowed in staged directory: {entry}")
        if not entry.is_dir() or entry.name not in ALLOWED_SUBDIRS:
            raise ValueError(
                f"unexpected entry {entry.name!r} in staged directory "
                f"(allowed: {', '.join(ALLOWED_SUBDIRS)})"
            )
        for child in sorted(entry.iterdir()):
            if child.is_symlink() or not child.is_file():
                raise ValueError(f"expected regular non-symlink file, got {child}")
            if child.name != expected_name:
                raise ValueError(
                    f"unexpected staged file {entry.name}/{child.name} "
                    f"(expected {entry.name}/{expected_name})"
                )
            found.append((f"{entry.name}/{child.name}", child))

    if not found:
        raise ValueError(
            f"no staged files found in {staged_dir} for package {package!r}"
        )
    return found


def check_ruby_syntax(staged_files: list[tuple[str, Path]]) -> None:
    ruby = shutil.which("ruby")
    if ruby is None:
        raise RuntimeError(
            "ruby executable not found (pass --skip-ruby-check to bypass)"
        )
    for rel, path in staged_files:
        proc = subprocess.run(
            [ruby, "-c", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout).strip()
            raise RuntimeError(f"ruby syntax check failed for {rel}: {detail}")


def extract_versions_from_file(path: Path, rel: str) -> list[str]:
    versions: list[str] = []
    has_version_line = False
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        if raw_line.lstrip().startswith("#"):
            continue
        version_match = VERSION_LINE_RE.match(raw_line)
        if version_match:
            has_version_line = True
            ver = version_match.group(1)
            parse_semver(ver)
            versions.append(ver)
        for url_ver in RELEASE_URL_VERSION_RE.findall(raw_line):
            parse_semver(url_ver)
            versions.append(url_ver)

    if rel.startswith("Casks/") and not has_version_line:
        raise ValueError(f"cask {rel} is missing an explicit version stanza")
    if not versions:
        raise ValueError(f"could not determine version from {rel}")
    return versions


def validate_staged_versions(
    staged_files: list[tuple[str, Path]], expected_version: str
) -> None:
    for rel, path in staged_files:
        for found_ver in extract_versions_from_file(path, rel):
            if found_ver != expected_version:
                raise ValueError(
                    f"staged {rel} contains version {found_ver!r}, expected {expected_version!r}"
                )


def assert_no_tap_symlinks(tap_repo: Path, package: str) -> None:
    if tap_repo.is_symlink() or not tap_repo.is_dir():
        raise ValueError(f"tap repository path {tap_repo} is not a real directory")
    for subdir in ALLOWED_SUBDIRS:
        parent = tap_repo / subdir
        if parent.is_symlink():
            raise ValueError(f"tap subdirectory {parent} must not be a symlink")
        if parent.exists() and not parent.is_dir():
            raise ValueError(f"tap subdirectory {parent} is not a directory")
        target = parent / f"{package}.rb"
        if target.is_symlink():
            raise ValueError(f"tap target file {target} must not be a symlink")
        if target.exists() and not target.is_file():
            raise ValueError(f"tap target path {target} is not a regular file")


def should_update_package(
    tap_repo: Path, package: str, new_version: str
) -> tuple[bool, str | None]:
    assert_no_tap_symlinks(tap_repo, package)
    new_parsed = parse_semver(new_version)
    new_is_stable = "-" not in new_version

    for subdir in ALLOWED_SUBDIRS:
        rel = f"{subdir}/{package}.rb"
        target = tap_repo / rel
        if not target.exists():
            continue
        for current in extract_versions_from_file(target, rel):
            cur_parsed = parse_semver(current)
            cur_is_stable = "-" not in current
            if cur_is_stable and not new_is_stable:
                return (
                    False,
                    f"existing {rel} has stable version {current}, refusing prerelease {new_version}",
                )
            if new_parsed < cur_parsed:
                return (
                    False,
                    f"existing {rel} has newer version {current}, refusing downgrade to {new_version}",
                )
    return (True, None)


def staged_matches_existing(
    tap_repo: Path, staged_files: list[tuple[str, Path]]
) -> bool:
    for rel, src in staged_files:
        dst = tap_repo / rel
        if dst.is_symlink() or not dst.is_file():
            return False
        if src.read_bytes() != dst.read_bytes():
            return False
    return True


def run_git(
    tap_repo: Path, args: list[str], *, check: bool = True
) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=tap_repo,
        capture_output=True,
        text=True,
        check=False,
    )
    if check and proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {detail}")
    return proc


def assert_clean_tap_repo(tap_repo: Path) -> None:
    toplevel = Path(run_git(tap_repo, ["rev-parse", "--show-toplevel"]).stdout.strip()).resolve()
    if toplevel != tap_repo.resolve():
        raise RuntimeError(
            f"tap repository path {tap_repo} is not a git worktree root (root is {toplevel})"
        )
    status = run_git(tap_repo, ["status", "--porcelain"]).stdout.strip()
    if status:
        raise RuntimeError(
            f"tap repository {tap_repo} has uncommitted changes:\n{status}"
        )
    upstream = run_git(
        tap_repo, ["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], check=False
    )
    if upstream.returncode == 0:
        ahead = int(run_git(tap_repo, ["rev-list", "--count", "@{u}..HEAD"]).stdout.strip())
        if ahead > 0:
            raise RuntimeError(
                f"tap repository {tap_repo} has {ahead} unpushed commit(s); refusing to run"
            )


def copy_staged_files(
    tap_repo: Path, package: str, staged_files: list[tuple[str, Path]]
) -> list[str]:
    assert_no_tap_symlinks(tap_repo, package)
    rel_paths: list[str] = []
    for rel, src in staged_files:
        dst = tap_repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        rel_paths.append(rel)
    return rel_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate and publish rendered Formula/Cask files to homebrew-tap."
    )
    parser.add_argument("--package", required=True, help="Package name (e.g. baro, oap, pace)")
    parser.add_argument("--tag", required=True, help="Release git tag (e.g. v0.1.0-alpha.5)")
    parser.add_argument(
        "--staged-dir", required=True, type=Path, help="Directory holding Formula/ and/or Casks/"
    )
    parser.add_argument(
        "--tap-repo", required=True, type=Path, help="Checkout path of mattpjohnston/homebrew-tap"
    )
    parser.add_argument("--branch", default="main", help="Target branch on origin (default: main)")
    parser.add_argument(
        "--stable-only", action="store_true", help="Reject prerelease tags containing '-'"
    )
    parser.add_argument(
        "--max-retries", type=int, default=3, help="Maximum push attempts (default: 3)"
    )
    parser.add_argument(
        "--skip-ruby-check", action="store_true", help="Skip ruby -c syntax validation"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="Validate and report planned changes without writing"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.max_retries < 1:
        print("Error: --max-retries must be >= 1", file=sys.stderr)
        return 2

    try:
        package = validate_package(args.package)
        new_version = validate_tag(args.tag, stable_only=args.stable_only)
        staged_files = collect_staged_files(args.staged_dir, package)
        validate_staged_versions(staged_files, new_version)
        if not args.skip_ruby_check:
            check_ruby_syntax(staged_files)

        tap_repo: Path = args.tap_repo
        assert_no_tap_symlinks(tap_repo, package)

        if args.dry_run:
            allowed, reason = should_update_package(tap_repo, package, new_version)
            if not allowed:
                print(f"Skipping homebrew-tap update for {package} {args.tag} ({reason})")
                return 0
            if staged_matches_existing(tap_repo, staged_files):
                print(f"homebrew-tap already up to date for {package} {args.tag}")
                return 0
            planned = ", ".join(rel for rel, _ in staged_files)
            print(f"Dry run: would update {package} to {args.tag} ({planned})")
            return 0

        assert_clean_tap_repo(tap_repo)
        branch = validate_branch(args.branch, tap_repo)

        last_error = ""
        for attempt in range(1, args.max_retries + 1):
            allowed, reason = should_update_package(tap_repo, package, new_version)
            if not allowed:
                print(f"Skipping homebrew-tap update for {package} {args.tag} ({reason})")
                return 0

            rel_paths = copy_staged_files(tap_repo, package, staged_files)
            status = run_git(tap_repo, ["status", "--porcelain", "--", *rel_paths]).stdout.strip()
            if not status:
                print(f"homebrew-tap already up to date for {package} {args.tag}")
                return 0

            run_git(tap_repo, ["add", "--", *rel_paths])
            run_git(
                tap_repo,
                [
                    "-c",
                    f"user.name={BOT_NAME}",
                    "-c",
                    f"user.email={BOT_EMAIL}",
                    "commit",
                    "-m",
                    f"Update {package} to {args.tag}",
                ],
            )
            push = run_git(tap_repo, ["push", "origin", "--", f"HEAD:{branch}"], check=False)
            if push.returncode == 0:
                print(f"Updated {package} to {args.tag} ({', '.join(rel_paths)})")
                return 0

            last_error = (push.stderr or push.stdout).strip()
            if attempt < args.max_retries:
                print(
                    f"Push attempt {attempt}/{args.max_retries} failed; fetching origin/{branch} and retrying",
                    file=sys.stderr,
                )
                run_git(tap_repo, ["fetch", "origin", "--", branch])
                run_git(tap_repo, ["reset", "--hard", "FETCH_HEAD"])
                time.sleep(attempt)

        raise RuntimeError(
            f"failed to push {package} {args.tag} after {args.max_retries} attempts: {last_error}"
        )
    except Exception as exc:  # noqa: BLE001
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
