# homebrew-tap

Homebrew tap for `mattpjohnston` packages (`baro`, `pace`, `oap`, and `passdown`).

## Install

```sh
brew tap mattpjohnston/tap
```

### Baro

macOS (Apple Silicon desktop app plus `baro` and `barod` CLI tools):

```sh
brew install --cask mattpjohnston/tap/baro
xattr -dr com.apple.quarantine /Applications/Baro.app
```

Linux (x86-64 desktop, TUI, CLI, and daemon binaries):

```sh
brew install mattpjohnston/tap/baro
```

### Pace

macOS desktop app and CLI/TUI:

```sh
brew install --cask mattpjohnston/tap/pace
xattr -cr /Applications/pace.app
```

CLI and TUI only (macOS and Linux x86-64):

```sh
brew install mattpjohnston/tap/pace
```

### Open Agent Platform (`oap`)

macOS and Linux (arm64 and x86-64):

```sh
brew install mattpjohnston/tap/oap
```

### Passdown

macOS and Linux (arm64 and x86-64):

```sh
brew install mattpjohnston/tap/passdown
```

## Automatic tap updates

Releasing repositories share one repository secret named `HOMEBREW_TAP_TOKEN`. It holds a single fine-grained personal access token scoped to `mattpjohnston/homebrew-tap` with `Contents: Read and write` (`Metadata: Read-only` is added automatically). Because `mattpjohnston` is a personal GitHub account, GitHub does not support organization-level secrets, so the same secret is synced into each releasing repository.

Set or rotate the token across repositories with one hidden prompt:

```sh
./scripts/sync-tap-token [owner/repo ...]
```

With no repository arguments, the script discovers every `mattpjohnston/<repo>` homepage listed in `Formula/*.rb` and `Casks/*.rb`. Pass `--only-missing` to leave repositories that already define `HOMEBREW_TAP_TOKEN` untouched.

### Release workflow contract

Each releasing repository runs a serialized `homebrew-tap` job gated on `secrets.HOMEBREW_TAP_TOKEN`. It renders updated files into `tap-stage/out` using its own `packaging/homebrew/render-tap.py`, checks out `mattpjohnston/homebrew-tap` into `tap-repo`, and invokes the shared updater:

```sh
python3 tap-repo/scripts/update-tap.py \
  --package <pkg> \
  --tag "$TAG" \
  --staged-dir tap-stage/out \
  --tap-repo tap-repo
```

Pass `--stable-only` for packages that only publish stable releases. The updater validates staged filenames, checks Ruby syntax with `ruby -c`, blocks downgrades and prereleases overwriting stable releases, commits only when files change, and retries push races against `origin/main`.
