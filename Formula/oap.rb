class Oap < Formula
  desc "Open Agent Platform CLI, sandboxed runner, and session viewer"
  homepage "https://github.com/mattpjohnston/open-agent-platform"
  version "0.5.0"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/mattpjohnston/open-agent-platform/releases/download/v0.5.0/oap_v0.5.0_darwin_arm64.tar.gz"
      sha256 "de90ac28ba42478e27c498b0ace6c935e19c5957c1b2bd7cf86640fe76e6dc3e"
    end

    on_intel do
      url "https://github.com/mattpjohnston/open-agent-platform/releases/download/v0.5.0/oap_v0.5.0_darwin_amd64.tar.gz"
      sha256 "913f34009fdabd61af9a588ccdf7332ba3640b76c99ed55889635ca7884678f4"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/mattpjohnston/open-agent-platform/releases/download/v0.5.0/oap_v0.5.0_linux_arm64.tar.gz"
      sha256 "455458fd3c7368f7e8f5067beea430de18768142cd87aa6a7afe22f059a503d3"
    end

    on_intel do
      url "https://github.com/mattpjohnston/open-agent-platform/releases/download/v0.5.0/oap_v0.5.0_linux_amd64.tar.gz"
      sha256 "60fb08d65c397700f65e2c31d840571fbc35a6fe32f983334315710c8727e234"
    end
  end

  def install
    bin.install "oap"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/oap version")
  end
end
