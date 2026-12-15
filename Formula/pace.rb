class Pace < Formula
  desc "Lightweight AI quota pacing monitor CLI and TUI"
  homepage "https://github.com/mattpjohnston/pace"
  version "1.3.2"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.2/pace-v1.3.2-aarch64-apple-darwin.tar.gz"
      sha256 "08a8861aa9502f611bd31cc2870aeb0d41230a8c90693185aeb70b77d9f6bbab"
    end

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.2/pace-v1.3.2-x86_64-apple-darwin.tar.gz"
      sha256 "da8b3196e19f0500d2f5e944e112d2be656d1297be279a4a21c5009d8df512df"
    end
  end

  on_linux do
    depends_on arch: :x86_64

    on_intel do
      url "https://github.com/mattpjohnston/pace/releases/download/v1.3.2/pace-v1.3.2-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "f84bf45923eed73e4a6644f4bd589709c115fd07e9d72e15067fa32847c8fb86"
    end
  end

  def install
    bin.install "pace"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/pace --version")
  end
end
