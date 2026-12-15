class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.3.1"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.1/pace-v1.3.1-aarch64-apple-darwin.tar.gz"
      sha256 "b0ec5e64f6862f3ccbd2c610ee560c62e5fdb16bdfc27bbd94231572155be6a9"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.1/pace-v1.3.1-x86_64-apple-darwin.tar.gz"
      sha256 "a4e1fedd2c60900ec92a996fda732d6419cb11c21c3abdbe5d7d1f1eea800902"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.1/pace-v1.3.1-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "0fc86b9c3425e45580cde1fb7e2041042e2b43e4d28bd9bcfc0109500324f0b0"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
