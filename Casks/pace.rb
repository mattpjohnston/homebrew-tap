cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.6.0"
  sha256 arm:   "43ebe750d0c1f020d67c2435c3ddbec5b32e500db70ff66fa5589680bc179466",
         intel: "deb1eacd346985eb6ec553aa39ab9822e5022ae7fd3b2bc74967d7e018bb003a"

  url "https://github.com/mattpjohnston/pace/releases/download/v#{version}/pace_#{version}_#{arch}.dmg"
  name "pace"
  desc "Modern AI quota pacing monitor (tray app + CLI/TUI)"
  homepage "https://github.com/mattpjohnston/pace"

  livecheck do
    url :url
    strategy :github_latest
  end

  depends_on :macos

  app "pace.app"
  binary "#{appdir}/pace.app/Contents/MacOS/pace"

  uninstall quit: "dev.mattpjohnston.pace"

  zap trash: "~/.cache/pace"

  caveats <<~EOS
    macOS builds are currently unsigned. Before the first launch, clear Gatekeeper quarantine:
      xattr -cr #{appdir}/pace.app
  EOS
end
