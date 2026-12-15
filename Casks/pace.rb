cask "pace" do
  arch arm: "aarch64", intel: "x64"

  version "1.3.4"
  sha256 arm: "b3fa00904b0e2ea64a3fcc38f0eaa9e816e757305320ca95981299e5ce015e82",
         intel: "68adff6eced1a48c01b8ea08fba8fd0c482bb58adba8715caf683119b3fd805e"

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
