cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.3.1"
  sha256 arm: "dd0bb1aaa3fdae7ce7e2056dc5d5278f61a5168c54f6a6f0c45f137f2cc60c63",
         intel: "70d5883a56cb69518d8fd96ac42f7f7f0fb7601853513fc3637e12650c3dfc87"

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
