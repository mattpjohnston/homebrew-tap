class Passdown < Formula
  desc "Pass what one coding agent learns to the next"
  homepage "https://github.com/mattpjohnston/passdown"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.2/passdown-v0.1.2-aarch64-apple-darwin.tar.gz"
      sha256 "0b9f025d7d50b9b6667f267e233ce05a865ab8733b4f7def3bd06718e02ba9e7"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.2/passdown-v0.1.2-x86_64-apple-darwin.tar.gz"
      sha256 "c6c7c184e8356760fb6879995c5cddec51893ff1f5febc000678c6ec45f87fda"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.2/passdown-v0.1.2-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "8810e5144833a93a59a988f4cd07436edbaeef150a4f487eae19c12b2278689d"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.2/passdown-v0.1.2-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "8fda77ad347fac9fe433c929bf254a50051d14c4a857a0ae5ac14f4f6f6f58d1"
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
