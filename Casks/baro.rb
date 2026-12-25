cask "baro" do
  version "0.1.0-alpha.9"
  sha256 "3fa897ce8235d9c960085fe3a624600bc6907f0a8d2fda94792c6c77f5a8be31"

  url "https://github.com/mattpjohnston/baro/releases/download/v#{version}/baro-v#{version}-aarch64-apple-darwin.dmg"
  name "Baro"
  desc "Cross-platform system and workload monitor (desktop, TUI, and CLI)"
  homepage "https://github.com/mattpjohnston/baro"

  livecheck do
    url :url
    strategy :github_releases
  end

  depends_on arch: :arm64
  depends_on macos: :big_sur

  app "Baro.app"
  binary "#{appdir}/Baro.app/Contents/MacOS/baro"
  binary "#{appdir}/Baro.app/Contents/MacOS/barod"

  uninstall quit: "com.github.mattpjohnston.baro"

  caveats <<~EOS
    macOS builds are currently ad hoc signed and unnotarized. Before the first launch, clear Gatekeeper quarantine:
      xattr -dr com.apple.quarantine #{appdir}/Baro.app
  EOS

  zap trash: [
    "~/.config/baro",
  ]
end
