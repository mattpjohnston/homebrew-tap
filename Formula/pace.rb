class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.2.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.2.0/pace-v1.2.0-aarch64-apple-darwin.tar.gz"
      sha256 "86c6c3fc02ca5d3d7591954c904288b80c5bf8f801fcd857627ccad934a24b59"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.2.0/pace-v1.2.0-x86_64-apple-darwin.tar.gz"
      sha256 "6a677efd288506a92f9f8fc1ec3e23c5382e6a821a0a16fa0224cf5e9b333b04"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.2.0/pace-v1.2.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "2238447ee13e640f9d16b8da3b06483115a4b4b62efda290ebf6107a75656abb"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
