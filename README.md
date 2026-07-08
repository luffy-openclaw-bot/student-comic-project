# Student Comic Project 🎨

> 將小學生作文轉化為 AI 漫畫，激發孩子的創作動力和滿足感。

## 概念

小朋友寫完作文後，透過 AI 將佢哋嘅故事轉化成一格一格嘅漫畫。
當小朋友見到自己寫嘅故事變成真正嘅漫畫作品，嗰種「我嘅故事變成漫畫！」嘅興奮感同滿足感，
係推動佢哋繼續創作嘅強大動力。

## 技術方案

- **AI 圖像生成**: Flux Kontext Pro (fluxapi.ai)
- **Prompt 框架**: 三層結構確保畫風同角色一致
  - `STYLE_LOCK` — 固定風格描述（Ghibli 風兒童插畫）
  - `CHARACTER_BLOCK` — 精確角色外貌描述（每格重複）
  - `SCENE_BLOCK` — 場景、動作、情緒（每格不同）
- **排版**: HTML/CSS 漫畫版面（對白氣泡 + 旁白框 + 音效字）
- **自動化**: Python 腳本，改參數即用

## 項目結構

```
student-comic-project/
├── README.md                  # 你在這裡
├── src/
│   └── comic_generator.py      # 自動生成腳本
├── docs/
│   └── prompt-framework.md     # 完整 Prompt 框架文檔
├── examples/
│   ├── wenwen-essay.txt        # 原始作文
│   ├── wenwen-v1/              # V1 輸出（無統一框架）
│   │   ├── comic-storyboard.html
│   │   └── panels/             # AI 生成嘅圖片
│   └── wenwen-v2/              # V2 輸出（統一畫風框架）
│       ├── comic-storyboard.html
│       └── panels/             # AI 生成嘅圖片
└── output/                    # 未來生成嘅漫畫輸出目錄
```

## 快速開始

### 1. 設定 API Key

在環境變數中設定 FluxAPI key：
```bash
export FLUXAPI_KEY="your-api-key-here"
```

### 2. 修改故事配置

編輯 `src/comic_generator.py` 中的 `STORY_CONFIG`：
- `title`: 故事標題
- `author`: 學生姓名班級
- `characters`: 角色外貌描述（精確描述髮型、服裝等）
- `panels`: 分鏡列表（每格的場景、動作、情緒）

### 3. 預覽 Prompt（不消耗 credit）

```bash
python3 src/comic_generator.py --preview
```

### 4. 正式生成（消耗 credit = 分鏡數量）

```bash
python3 src/comic_generator.py
```

### 5. 排版組合

生成圖片後，用 HTML 模板組合漫畫版面。
參考 `examples/wenwen-v2/comic-storyboard.html` 的結構。

## 排版元素避撞機制

漫畫面板內的疊加元素（旁白、對白框、SFX、Manpu 符號、Caption），
透過 `_resolve_panel_overlaps()` 函數自動分配位置，確保唔會互相遮擋。

### 元素優先級（先放置者優先）

| 優先級 | 元素 | 預設位置 |
|--------|------|----------|
| 1 | 旁白 (Narration) | 四角（top-left / top-right / bottom-left / bottom-right） |
| 2 | 對白框 (Speech Bubbles) | 底部左右（bottom-left / bottom-right），如有需要向上移動 |
| 3 | SFX 音效字 | 頂部中央，如遮擋旁白則自動下移 |
| 4 | Manpu 符號 | 四角，如位置被佔用自動調轉方向 |
| 5 | Caption | 底部左側，如被遮擋則移至右側 |

### 演算法

1. 根據面板尺寸 (`width_pct × 840px`, `height_px`) 計算每個元素嘅估算 bounding box
2. 按優先級逐一放置元素：若新元素同已放置元素重疊，自動向上移動（氣泡）或翻轉方向（Manpu）
3. 若所有方向都衝突，以不完美但安全嘅方式放置，確保元素可讀

### 覆寫行為

LLM 嘅 `manpu_pos` 指示仍然生效，但系統會喺發現衝突時自動修正，確保視覺效果正確。

## Credit 管理

- 每格漫畫 = 1 credit
- 一篇作文通常 4-6 格 = 4-6 credits
- 用 `--preview` 預覽 prompt 不消耗 credit
- 生成前先確認剩餘 credit 數量

## 已知限制

- Flux API prompts 只支援英文（對白由後期排版加中文）
- 圖片 URL 有效期 14 天（必須及時下載）
- 角色一致性靠文字 prompt，非 100% 完美
- `flux-kontext-pro` 為標準模型；`flux-kontext-max` 適合複雜場景

## 路線圖

- [x] V1: 基本漫畫生成
- [x] V2: 統一畫風框架（STYLE_LOCK + CHARACTER_BLOCK）
- [ ] V3: 角色設定圖 + inputImage 參考模式
- [ ] 批量處理多篇作文
- [ ] 可選漫畫風格（日漫風、水彩風等）
- [ ] 自動故事拆解（AI 從作文提取分鏡）
- [ ] PDF/印刷版輸出
- [ ] Web UI 互動介面

## 貢獻

這是一個持續完善的專案。歡迎改進 prompt 框架、新增風格、優化排版。

## 授權

MIT License