class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.3.5"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.5/pace-v1.3.5-aarch64-apple-darwin.tar.gz"
      sha256 "3c727d6ecbe1e530642cb1dfbf5e6abd5684c4b3a37fc6914bbf42dedc21282b"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.5/pace-v1.3.5-x86_64-apple-darwin.tar.gz"
      sha256 "d76c70bc62986af37d2ec673638e7db92430dc51fe9a702bd1c8f277c26debc1"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.5/pace-v1.3.5-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "6a258199389ca6e11867e8808517087179e647b6ee0ce9e863af6cc03e34abe2"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
