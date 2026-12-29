class Passdown < Formula
  desc "Pass what one coding agent learns to the next"
  homepage "https://github.com/mattpjohnston/passdown"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.1/passdown-v0.1.1-aarch64-apple-darwin.tar.gz"
      sha256 "7515890646df71d275ee63cae197b75bdf157212351e142025f159bf161291a6"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.1/passdown-v0.1.1-x86_64-apple-darwin.tar.gz"
      sha256 "439d38274226f39b1204e75753984d8dea806c0104e4d0c0c0a34026a070c7a5"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.1/passdown-v0.1.1-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "37f923ab63f4efae83bf650f9ddc89c7992a9db29b6f2a8822a522a4e63ffe90"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.1/passdown-v0.1.1-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "974f556ab2261ce3d4438bf39c9c0a3aa7eecb7089221c2225d57d023da013a2"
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
