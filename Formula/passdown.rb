class Passdown < Formula
  desc "Pass what one coding agent learns to the next"
  homepage "https://github.com/mattpjohnston/passdown"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.3.0/passdown-v0.3.0-aarch64-apple-darwin.tar.gz"
      sha256 "b459b8a26899d1acda9f9d858caa5bd40f7ccf3d01fe4d7578d74458406c1f1c"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.3.0/passdown-v0.3.0-x86_64-apple-darwin.tar.gz"
      sha256 "e224007de62b4cfe6e9a1f9cc48746bdcd9cd34bdafa635c7cdd1e925c7f8893"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.3.0/passdown-v0.3.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "269792b679f7313310e7bac67d95192d4c52bccdc67d502cabe25d49ca341ae9"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.3.0/passdown-v0.3.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "21548c8401acdafd38a88fe14636a0c9a430adc1307cb8f6d1e340ebe3403141"
    end
  end

  def install
    bin.install "passdown"
  end

  test do
    assert_match "passdown #{version}", shell_output("#{bin}/passdown --version")
    assert_match(/\d+ passed/, shell_output("#{bin}/passdown self-test --format plain"))
  end
end
