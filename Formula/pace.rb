class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.3.6"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.6/pace-v1.3.6-aarch64-apple-darwin.tar.gz"
      sha256 "407301c728b3c2c0f85ff7e7b21bc7607f6ba1fd4c3792733b1676e66653cc9d"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.6/pace-v1.3.6-x86_64-apple-darwin.tar.gz"
      sha256 "311804bfa0668576766e647237ea52dde19cae64e21852b338c9ed3d3e6b7ea4"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.6/pace-v1.3.6-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "3581859b74429db8bad6bb20ca41e5be12b02093343a2dbcabeb0dda4f216946"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
