class Baro < Formula
  desc "Cross-platform system and workload monitor"
  homepage "https://github.com/mattpjohnston/baro"
  url "https://github.com/mattpjohnston/baro/releases/download/v0.1.0-alpha.5/baro-v0.1.0-alpha.5-x86_64-unknown-linux-gnu.tar.gz"
  version "0.1.0-alpha.5"
  sha256 "b81d043c21fb9ce30c6ac66c32ab488daf19faf08621b5440cf6f1785f2b0a02"
  license any_of: ["MIT", "Apache-2.0"]

  depends_on :linux
  depends_on arch: :x86_64

  def install
    bin.install "baro", "barod", "baro-gui"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/baro --version")
  end
end
