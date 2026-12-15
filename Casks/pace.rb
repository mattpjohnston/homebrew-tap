cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.3.2"
  sha256 arm: "fd0a402f6cf733512af5b67ddb1979d386c1fa9ebcf1368ecbf46ac7e9c4a5ce",
         intel: "c66ab5dd8ec322e23c4101f8f8b977fe0eab00568dcefcd21cfbd2d6737b666c"

  url "https://github.com/mattpjohnston/pace/releases/download/v#{version}/pace_#{version}_#{arch}.dmg"
  name "pace"
  desc "Modern AI quota pacing monitor (tray app + CLI/TUI)"
  homepage "https://github.com/mattpjohnston/pace"

  livecheck do
    url :url
    strategy :github_latest
  end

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
