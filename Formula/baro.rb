class Baro < Formula
  desc "Cross-platform system and workload monitor"
  homepage "https://github.com/mattpjohnston/baro"
  url "https://github.com/mattpjohnston/baro/releases/download/v0.1.0-alpha.8/baro-v0.1.0-alpha.8-x86_64-unknown-linux-gnu.tar.gz"
  sha256 "68723537d7432582cfdea01c122f98996849c85408d03b3040fe1faecd34bb66"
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
