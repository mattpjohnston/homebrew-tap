cask "baro" do
  version "0.1.0-alpha.7"
  sha256 "0782345ced1c6dd01c38ec0966473f157d7aea7487235296b1d836fe95e8b2ad"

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
