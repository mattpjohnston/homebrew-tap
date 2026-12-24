class Baro < Formula
  desc "Cross-platform system and workload monitor"
  homepage "https://github.com/mattpjohnston/baro"
  url "https://github.com/mattpjohnston/baro/releases/download/v0.1.0-alpha.7/baro-v0.1.0-alpha.7-x86_64-unknown-linux-gnu.tar.gz"
  sha256 "adfab218b7726149db1619390503640628a65103b1b92fa9acdceae0ce09916d"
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
