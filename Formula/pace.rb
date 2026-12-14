class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.3.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.0/pace-v1.3.0-aarch64-apple-darwin.tar.gz"
      sha256 "21e1aedddff39540945d92323b0079412611aa4a43bf333e80369def18d6eb42"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.0/pace-v1.3.0-x86_64-apple-darwin.tar.gz"
      sha256 "b138a46b7dc3e37b5fa21547fbeb862ce69cc6b704646a70b646dd64d32db182"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.0/pace-v1.3.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "ba68c610f96feb06a211d0275cf27ee7d4e9ff7f536a57a27cf40753c76a9f2c"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
