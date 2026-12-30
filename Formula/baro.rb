class Baro < Formula
  desc "Cross-platform system and workload monitor"
  homepage "https://github.com/mattpjohnston/baro"
  url "https://github.com/mattpjohnston/baro/releases/download/v0.1.0-alpha.11/baro-v0.1.0-alpha.11-x86_64-unknown-linux-gnu.tar.gz"
  sha256 "1b6fe0a919db0b78730cbed2ea1aa62d3176b4f2c68a3f071e1e9728ae2f6a48"
  license any_of: ["MIT", "Apache-2.0"]

  depends_on :linux
  depends_on arch: :x86_64

  def install
    bin.install "baro", "barod", "baro-gui"
    libexec.install "baro-net-pair"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/baro --version")
    assert_predicate libexec/"baro-net-pair", :executable?
  end
end
