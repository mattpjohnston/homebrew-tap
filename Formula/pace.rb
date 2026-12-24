class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.6.0/pace-v1.6.0-aarch64-apple-darwin.tar.gz"
      sha256 "179b1b5547df9497e1097922d77b22144814fbb58e0027b0d0a0aaea28991752"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.6.0/pace-v1.6.0-x86_64-apple-darwin.tar.gz"
      sha256 "3abf345ec611ab14263984d69883389a0c3de082c830221c234fbec6b16a6ef5"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.6.0/pace-v1.6.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "b9235c46c14c61299d81e9b40d8661bca61cc4ff75fadce6a0d8a1d6621edae4"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
