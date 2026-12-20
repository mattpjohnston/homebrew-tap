cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.5.0"
  sha256 arm: "ae9bdb13140fd3a916d50a822cce87bf5c6b39b76b9f6b50a260621db58efec5",
         intel: "6b613a277d379cc18aadd90dca8840b11dee854912b7491be15502ed3316ef11"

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

  uninstall quit: "dev.mattpjohnston.pace"

  caveats <<~EOS
    macOS builds are currently unsigned. Before the first launch, clear Gatekeeper quarantine:
      xattr -cr #{appdir}/pace.app
  EOS

  zap trash: [
    "~/.cache/pace",
  ]
end
