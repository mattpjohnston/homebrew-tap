cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.3.0"
  sha256 arm: "155e83a06faaa84811ffe8039f2c5fc636d988f6a4411f234edaf5da289774b5",
         intel: "6f1ce87f7f674eb427a5c9d19914b19c444ed91a8104f313a09519fb6293f629"

  url "https://github.com/mattpjohnston/pace/releases/download/v#{version}/pace_#{version}_#{arch}.dmg"
  name "pace"
  desc "Modern AI quota pacing monitor (tray app + CLI/TUI)"
  homepage "https://github.com/mattpjohnston/pace"

  livecheck do
    url :url
    strategy :github_latest
  end

  conflicts_with formula: "pace"

  app "pace.app"
  binary "#{appdir}/pace.app/Contents/MacOS/pace"

  caveats <<~EOS
    macOS builds are currently unsigned. Before the first launch, clear Gatekeeper quarantine:
      xattr -cr #{appdir}/pace.app
  EOS

  zap trash: [
    "~/.cache/pace",
  ]
end
