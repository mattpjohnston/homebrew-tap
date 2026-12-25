class Baro < Formula
  desc "Cross-platform system and workload monitor"
  homepage "https://github.com/mattpjohnston/baro"
  url "https://github.com/mattpjohnston/baro/releases/download/v0.1.0-alpha.9/baro-v0.1.0-alpha.9-x86_64-unknown-linux-gnu.tar.gz"
  sha256 "d896f1021ea6e7c856f48fcc67ce015de81de844fecea66686bf1661d81c9929"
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
