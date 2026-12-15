cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.3.3"
  sha256 arm: "e661fc0bb1c8516b097e7266dddaa0c261f0470f54f21dc09cc0abdf2a819a9d",
         intel: "9ee5e480699c1839f382f5170f6b8e4b591adce02858a7757c3f949746201b6c"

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
