# homebrew-tap

Homebrew tap for `mattpjohnston` packages (`baro`, `pace`, and `oap`).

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
