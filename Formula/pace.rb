class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.3.4"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.4/pace-v1.3.4-aarch64-apple-darwin.tar.gz"
      sha256 "e0988cb5c79523b49931b5c71d03ccc8fd029953be5f0f6fe57912f6592b184c"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.4/pace-v1.3.4-x86_64-apple-darwin.tar.gz"
      sha256 "cc6c0be5bba1f924059b3733c2be89e570a68a2825272b54efcfe8b81992b7f0"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.4/pace-v1.3.4-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "80e0db6be0ce34ad2f5518523b358929507f8d54e56631361a57719b886f0f48"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
