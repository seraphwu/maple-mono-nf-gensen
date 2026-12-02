cask "font-maple-mono-nf-gensen" do
  version "7.9.0"
  sha256 "0e7975897484e9fc69018c4a22be6a041d7c373007e0505597b676587655814d"

  url "https://github.com/seraphwu/maple-mono-nf-gensen/releases/download/v#{version}/MapleMonoNFGenSen-v#{version}.zip"
  name "Maple Mono NF GenSen"
  desc "Taiwan Traditional Chinese 2:1 strict monospace Nerd Font (Maple Mono NF + GenSenRounded2TW)"
  homepage "https://github.com/seraphwu/maple-mono-nf-gensen"

  livecheck do
    url :url
    strategy :github_latest
  end

  font "MapleMonoNFGenSen-Thin.ttf"
  font "MapleMonoNFGenSen-ThinItalic.ttf"
  font "MapleMonoNFGenSen-ExtraLight.ttf"
  font "MapleMonoNFGenSen-ExtraLightItalic.ttf"
  font "MapleMonoNFGenSen-Light.ttf"
  font "MapleMonoNFGenSen-LightItalic.ttf"
  font "MapleMonoNFGenSen-Regular.ttf"
  font "MapleMonoNFGenSen-Italic.ttf"
  font "MapleMonoNFGenSen-Medium.ttf"
  font "MapleMonoNFGenSen-MediumItalic.ttf"
  font "MapleMonoNFGenSen-SemiBold.ttf"
  font "MapleMonoNFGenSen-SemiBoldItalic.ttf"
  font "MapleMonoNFGenSen-Bold.ttf"
  font "MapleMonoNFGenSen-BoldItalic.ttf"
  font "MapleMonoNFGenSen-ExtraBold.ttf"
  font "MapleMonoNFGenSen-ExtraBoldItalic.ttf"
end
