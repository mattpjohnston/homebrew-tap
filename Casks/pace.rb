cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.2.0"
  sha256 arm: "2444629c7fbcef0e12b336458bad3bdfab580e9dda83a8880b71c8a4037f2f54",
         intel: "ff2a1806be16c1ab11a4692e5606e65b0d52f85eb817afe4532b1b9e8803e756"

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
