class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.4.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.4.0/pace-v1.4.0-aarch64-apple-darwin.tar.gz"
      sha256 "3d3b6c1654df564c6053dc17fc9ace26947fd3156ac8e9e2a5229eb448e5c494"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.4.0/pace-v1.4.0-x86_64-apple-darwin.tar.gz"
      sha256 "76ba548d6e8dfb548bde4ef57289b8033b5f5182ad49846465d50ccc3886a141"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.4.0/pace-v1.4.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "d317e0809ae6e52030df8ae29160691ede13189c3cc2baddcad452ae7084661e"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
