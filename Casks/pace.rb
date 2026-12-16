cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.3.5"
  sha256 arm: "8eef90bf7fbf78319cc60d064b5cd8077e5402baf0f1031038ffa204d20f1547",
         intel: "8ce0902771eb2119ce14ad78277cbf32c140b33e26aef901b6e1c3aa90a3c230"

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
