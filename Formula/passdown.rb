class Passdown < Formula
  desc "Pass what one coding agent learns to the next"
  homepage "https://github.com/mattpjohnston/passdown"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.0/passdown-v0.1.0-aarch64-apple-darwin.tar.gz"
      sha256 "d8f3aa54634c62a2eab4ed8d93fbeb6abe3e34f94788d9895d1cf6a70047f891"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.0/passdown-v0.1.0-x86_64-apple-darwin.tar.gz"
      sha256 "58892e4133111bfc5f32ca2fa47ac07793c4ca18e9548a7864cf15b872d3530f"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.0/passdown-v0.1.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "60286c1700b672becda6ba33d765a9f2c004370c01dd9b55eeef69c5c2c0eca7"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.0/passdown-v0.1.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "9381f17045bc790015a248b586abf3d68bdb6a0fdc6b3c2dfbeef0e9ade3410f"
    end
  end

  def install
    bin.install "passdown"
  end

  test do
    assert_match "passdown #{version}", shell_output("#{bin}/passdown --version")
    assert_match "8/8 passed", shell_output("#{bin}/passdown self-test --format plain")
  end
end
