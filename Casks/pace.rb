cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.3.6"
  sha256 arm: "5cd384621780cb0237e6b0f60791b04c2ccd419ea748075794512e8f7b75b37c",
         intel: "c5bf9c9e1843454c6c112d1841580d56d3f653b1d214578c3d6dfcd30e69dee0"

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
