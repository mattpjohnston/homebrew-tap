class Passdown < Formula
  desc "Pass what one coding agent learns to the next"
  homepage "https://github.com/mattpjohnston/passdown"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.3/passdown-v0.1.3-aarch64-apple-darwin.tar.gz"
      sha256 "8326d340f3e2a65c2366342f5f211fcd34c8bd419759a0846f479574c28237f3"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.3/passdown-v0.1.3-x86_64-apple-darwin.tar.gz"
      sha256 "2116cc9ca6e4cd2edde62dcb4192c69d5de2a906e20642ee5ce82e750dd23054"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.3/passdown-v0.1.3-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "b262f1d59005292b1497a9589cc36aa67690e8539dfa0051992f05dfa9015523"
    end

    on_intel do
      url "https://github.com/mattpjohnston/passdown/releases/download/v0.1.3/passdown-v0.1.3-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "3e3cb387ddfd9c15f68856a4d1022b04f2cc41b68e3087ac0beae85619b35a67"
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
