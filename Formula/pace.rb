class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.3.3"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.3/pace-v1.3.3-aarch64-apple-darwin.tar.gz"
      sha256 "5b65e42c33bc4e1edc6581f6db14fb696126e590a62c54f60c6cee28d0343034"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.3/pace-v1.3.3-x86_64-apple-darwin.tar.gz"
      sha256 "13b6eaad46fe62c2bb1c5dd5ab2371b4cd3f04f202b1a1cf2b34e8714aac9d02"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.3/pace-v1.3.3-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "5a0d0a5ea4f3eb7e25576eb44cf430d9a598224f956fc7b94d26ede42e8d552a"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
