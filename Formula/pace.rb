class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.5.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.5.0/pace-v1.5.0-aarch64-apple-darwin.tar.gz"
      sha256 "70059c9afe333c76893ed35aceeb27b23dcb8bdc5ab266b4c013c5d4af0a6e0d"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.5.0/pace-v1.5.0-x86_64-apple-darwin.tar.gz"
      sha256 "7dfa1db7c16ee9f9308fb2a7cf571602a592c6d0e6af2c7b20fd4ab5994c6a79"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.5.0/pace-v1.5.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "1e4950e78519ad0fc7f40ef13d36c9ab4564edfee0569d594c42d4f73a099f04"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
