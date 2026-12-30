class Passdown < Formula
  desc "Pass what one coding agent learns to the next"
  homepage "https://github.com/mattpjohnston/passdown"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.2.0/passdown-v0.2.0-aarch64-apple-darwin.tar.gz"
      sha256 "c393bbbfb9728c92a23b1090b1aface89c6aadd22ed9d3c60f5be048608815cb"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.2.0/passdown-v0.2.0-x86_64-apple-darwin.tar.gz"
      sha256 "f6c4945d83414bd1b44a463d8b9cddc71beb4542868e1605c7416022f65e81fe"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.2.0/passdown-v0.2.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "1ed8acb2d9c4a03676a2ec579bfdc32a4123e487a22e97dc482d38b5f0230a02"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.2.0/passdown-v0.2.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "f9e1f671c600eb91e808ef8954f7f0b863c3402a4fdd395f7c18c0fa783bf695"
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
