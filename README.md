# 楓泉等寬 月 · Maple Mono NF GenSen

> 當初其實只是想在 Maple Mono NF 裡，能好好用上**台灣正體中文的居中標點符號**與熟悉的台灣字形，所以才動手做了這套社群衍生字體。

一套結合 **[Maple Mono NF](https://github.com/subframe7536/maple-font)**（歐文圓角等寬、程式碼連字、Nerd Font 圖示）與台灣開源字體 **[ButTaiwan 源泉圓體 月（GenSenRounded2TW，TW 版）](https://github.com/ButTaiwan/gensen-font)** 的繁體中文 2:1 嚴格等寬程式碼字體建置專案。

🌐 **線上互動展示與 2:1 試打台**：[https://maple-mono-nf-gensen.seraphwu.workers.dev/](https://maple-mono-nf-gensen.seraphwu.workers.dev/)（獨立網站專案：[maple-mono-nf-gensen-web](https://github.com/seraphwu/maple-mono-nf-gensen-web)）

- **嚴格中英 2:1 等寬**：1 個繁體中文字元寬度精確等於 2 個歐文字元寬度（`1200 : 600`），Markdown 表格、終端機與程式碼註解對齊不跑版。
- **道地台灣繁體字形與居中標點**：專為台灣繁體中文使用者打造，完整收錄 `GenSenRounded2TW` v2.100 超過 34,190 個字形，所有核心中文標點（`，`、`。`、`、`、`；`、`：`、`？`、`！`、`「」`、`『』`、`（）`、`【】`、`《》`、`〈〉`、`～`）以及台灣居中刪節號 `⋯`（`U+22EF`）、兩點刪節號 `‥`（`U+2025`）皆為**台灣標準居中 2 格寬**，同時收錄注音符號與 2,688 個 CJK Ext-B 以上罕用字。
- **終端機零破版相容設計**：對於 Unicode 模糊寬度（East Asian Ambiguous）字元如 `…`（`U+2026`）與 `—`（`U+2014`），預設保留 Maple 原生 1 格寬以確保終端機／CLI 不重疊吃字；若偏好純寫作排版，也可在 `config.json` 的 `override_codepoints` 填入 `["U+2026", "U+2014"]` 一鍵覆寫為 2 格居中版本。
- **原汁原味保留 Maple Mono NF 特性**：完整保留 Maple Mono NF v7.9 的所有 `GSUB` 程式碼連字（`=>`、`!==`、`===`、`->` 等）與 Nerd Font 圖示。
- **全套 16 款字重與斜體**：涵蓋 Thin (100) ～ ExtraBold (800) 共 8 種粗細，各含正體與同步 10° 傾斜的中英文斜體。
- **通用可擴充管線**：只需修改 [`config.json`](config.json)，即可快速替換成其他 ButTaiwan 開源字體（源石黑體、源樣黑體、源樣明體、源流明體、源雲明體）。

---

## 預覽效果

### 2:1 嚴格等寬、Markdown 表格、連字與台灣字形

![2:1 對齊與台灣字形預覽](assets/preview.png)

### 全套 16 款字重正體／斜體階梯（100 ～ 800）

![全字重階梯預覽](assets/preview-weights.png)

---

## 完整 16 款字重對照表

| 粗細名稱 | `fontWeight` | 正體檔案 | 斜體檔案（10°） | 搭配源泉圓體字重 |
| --- | :---: | --- | --- | :---: |
| **Thin** | `100` | `MapleMonoNFGenSen-Thin.ttf` | `MapleMonoNFGenSen-ThinItalic.ttf` | `EL` (ExtraLight) |
| **ExtraLight** | `200` | `MapleMonoNFGenSen-ExtraLight.ttf` | `MapleMonoNFGenSen-ExtraLightItalic.ttf` | `EL` (ExtraLight) |
| **Light** | `300` | `MapleMonoNFGenSen-Light.ttf` | `MapleMonoNFGenSen-LightItalic.ttf` | `L` (Light) |
| **Regular** | `400` | `MapleMonoNFGenSen-Regular.ttf` | `MapleMonoNFGenSen-Italic.ttf` | `R` (Regular) |
| **Medium** | `500` | `MapleMonoNFGenSen-Medium.ttf` | `MapleMonoNFGenSen-MediumItalic.ttf` | `M` (Medium) |
| **SemiBold** | `600` | `MapleMonoNFGenSen-SemiBold.ttf` | `MapleMonoNFGenSen-SemiBoldItalic.ttf` | `M` (Medium) |
| **Bold** | `700` | `MapleMonoNFGenSen-Bold.ttf` | `MapleMonoNFGenSen-BoldItalic.ttf` | `B` (Bold) |
| **ExtraBold** | `800` | `MapleMonoNFGenSen-ExtraBold.ttf` | `MapleMonoNFGenSen-ExtraBoldItalic.ttf` | `H` (Heavy) |

---

## 直接下載與安裝（推薦）

### 方法一：使用 Scoop 安裝（Windows 推薦）

支援加入 Bucket（後續可透過 `scoop update` 自動更新）：

```powershell
scoop bucket add maple-gensen https://github.com/seraphwu/maple-mono-nf-gensen
scoop install maple-gensen/Maple-Mono-NF-GenSen
```

或免加 Bucket 直接一行安裝：

```powershell
scoop install https://raw.githubusercontent.com/seraphwu/maple-mono-nf-gensen/main/bucket/Maple-Mono-NF-GenSen.json
```

### 方法二：使用 Homebrew 安裝（macOS 推薦）

加入 Tap 後即可透過 Homebrew Cask 安裝全套 16 款字重，後續也能用 `brew upgrade` 更新：

```bash
brew tap seraphwu/maple-gensen https://github.com/seraphwu/maple-mono-nf-gensen
brew install --cask font-maple-mono-nf-gensen
```

### 方法三：手動下載壓縮檔

前往 [GitHub Releases](https://github.com/seraphwu/maple-mono-nf-gensen/releases) 下載最新版本的 `MapleMonoNFGenSen-v7.9.0.zip`，解壓縮後全選 `.ttf` 檔右鍵安裝即可使用全套 16 款字重。

---

## 快速自行建置

### 環境需求
- Python 3.11 ～ 3.13（推薦使用 [uv](https://docs.astral.sh/uv/) 管理環境）

### 1. 安裝相依套件

```bash
uv sync --python 3.12
```

### 2. 下載上游字體

自動下載並解壓縮 `MapleMono-NF-unhinted.zip` 與 `GenSenRounded2TW-otf.zip` 至 `upstream/`：

```bash
uv run scripts/download.py
```

### 3. 建置字體

建置預設四款核心字重（`Regular`、`Italic`、`Bold`、`BoldItalic`，4 核約 40 秒）：

```bash
uv run scripts/build.py --workers 4
```

建置完整 16 款字重與斜體（Thin ～ ExtraBold）：

```bash
uv run scripts/build.py --all --workers 6
```

或指定需要的字重：

```bash
uv run scripts/build.py --styles Light LightItalic Regular Italic Bold BoldItalic --workers 4
```

### 4. 自動化驗證與視覺測試

驗證所有輸出字型的 2:1 寬度契約、台灣繁體與 Ext-B 收錄、Nerd Font 碼位、`GSUB` 連字、`OS/2` 繁體語系旗標，並於 `dist/` 產生實際像素渲染測試圖與瀏覽器預覽頁：

```bash
uv run scripts/verify.py
```

---

## 編輯器與終端機設定範例

安裝 `dist/` 中的 `.ttf` 字型檔後，將字體設為 **`Maple Mono NF GenSen`**：

### VS Code (`settings.json`)

```json
{
  "editor.fontFamily": "'Maple Mono NF GenSen', monospace",
  "editor.fontLigatures": true,
  "editor.fontWeight": "400",
  "terminal.integrated.fontFamily": "'Maple Mono NF GenSen'"
}
```

### Windows Terminal (`settings.json`)

```json
{
  "profiles": {
    "defaults": {
      "font": {
        "face": "Maple Mono NF GenSen",
        "size": 12
      }
    }
  }
}
```

---

## 技術實作原理

1. **直接輪廓轉換與注入（保留原生 GSUB）**：
   - 直接從 ButTaiwan OTF 的 `CFF` 表讀取 `MapleMono-NF` 缺少的所有 Unicode 碼位，使用 `fontTools` 的 `TransformPen` → `Cu2QuPen` → `TTGlyphPen` 單趟轉為 TrueType 二次貝茲輪廓並注入 `MapleMono-NF` 的 `glyf`/`hmtx`/`cmap`（同時維護 BMP Format 4 與全 Unicode Format 12）。
   - 不走破壞性的整檔 merge，因此 Maple Mono 複雜的 `GSUB` 程式碼連字與 OpenType 特性完全不受影響。
2. **嚴格 2:1 等寬與錨點對齊**：
   - `MapleMono-NF` 與 `GenSenRounded2TW` 皆為 `UPM = 1000`，單一歐文寬度為 `600`。
   - 依原始寬度自動分流：零寬字元維持 `0`、半形字元（如半形片假名）鎖定 `600`、全形漢字／標點／注音／假名／韓文一律鎖定 `1200`。
   - 縮放與平移皆以**原始全形格中心**（而非字形外框中心）為基準，確保「」、（）靠邊對齊與台灣居中標點位置不跑偏。
3. **斜體同步與系統識別**：
   - 斜體字重自動對 CJK 字形施加與 Maple Mono Italic 相同的 `10°` 水平錯切（Shear）。
   - 正確設定 Windows GDI（4-style）與 DirectWrite（Typographic ID 16/17）命名表、`post.isFixedPitch = 1`、`OS/2.xAvgCharWidth = 600` 及繁體中文 Big5 CodePage 旗標。

---

## 替換為其他 ButTaiwan 系列字體

只需編輯 [`config.json`](config.json) 中的 `family_name`、`ps_prefix` 與 `upstream.cjk_*`（檔案內 `presets_reference` 已附各系列參考格式），即可套用到其他 ButTaiwan 字體：

| 字體系列 | 上游專案 | 風格 | `cjk_file_pattern` |
| --- | --- | --- | --- |
| **源泉圓體 月**（預設） | [ButTaiwan/gensen-font](https://github.com/ButTaiwan/gensen-font) | TW 版圓體（最搭 Maple Mono） | `GenSenRounded2TW-{weight}.otf` |
| **源石黑體** | [ButTaiwan/genseki-font](https://github.com/ButTaiwan/genseki-font) | 現代黑體 | `GenSekiGothic2TW-{weight}.otf` |
| **源樣黑體** | [ButTaiwan/genyog-font](https://github.com/ButTaiwan/genyog-font) | 傳統黑體 | `GenYoGothic2TW-{weight}.otf` |
| **源樣明體** | [ButTaiwan/genyo-font](https://github.com/ButTaiwan/genyo-font) | 傳統明體 | `GenYoMin2TW-{weight}.otf` |
| **源流明體** | [ButTaiwan/genryu-font](https://github.com/ButTaiwan/genryu-font) | 現代修長明體 | `GenRyuMin2TW-{weight}.otf` |
| **源雲明體** | [ButTaiwan/genwan-font](https://github.com/ButTaiwan/genwan-font) | 傳統印刷明體 | `GenWanMin2TW-{weight}.otf` |

若想微調中文視覺比例，可調整 `config.json` 的 `geometry.cjk_scale`（預設 `1.08`，建議範圍 `1.04 ~ 1.12`）與 `geometry.cjk_y_offset`（預設 `-15`）後重新建置。

---

## 專案結構

```text
maple-mono-nf-gensen/
├── assets/               # README 預覽圖
├── bucket/               # Scoop Bucket Manifest (Maple-Mono-NF-GenSen.json)
├── Casks/                # Homebrew Cask Formula (font-maple-mono-nf-gensen.rb)
├── scripts/
│   ├── download.py       # 下載上游 Maple Mono NF 與 ButTaiwan OTF
│   ├── build.py          # 核心轉換、2:1 對齊與字型合成腳本
│   ├── verify.py         # 自動化 2:1 驗證與視覺預覽產生器
│   └── inspect_fonts.py  # 字型幾何與 cmap 分析工具
├── config.json           # 字體名稱、幾何參數與字重對照設定
├── pyproject.toml        # Python 環境與相依套件（uv）
├── LICENSE               # SIL Open Font License 1.1
└── README.md
```

---

## 致謝與授權

- 歐文基底、連字與 Nerd Font：[subframe7536/maple-font](https://github.com/subframe7536/maple-font)（SIL Open Font License 1.1）
- 繁體中文字形基底：[ButTaiwan/gensen-font](https://github.com/ButTaiwan/gensen-font) 源泉圓體 月（GenSenRounded2TW，SIL Open Font License 1.1）
- 本專案為非官方社群衍生建置，專案與衍生字體同樣採用 [SIL Open Font License 1.1](LICENSE) 授權。
