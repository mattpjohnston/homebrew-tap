cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.4.0"
  sha256 arm: "e3e7a460be2b8ff911ea48e280f8cabd01b30af3327c39822c272c6b097e19bc",
         intel: "b9525f9b46edb737150206e7972cdcadd954bc896ce3e22d058434602110b7ef"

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
