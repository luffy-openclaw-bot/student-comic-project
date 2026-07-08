# Change Log — Student Comic Project

> 記錄整個構思由萌芽到現時嘅所有轉變、新增內容、設計決策同教訓。
> 目的：讓未來嘅自己（或接手嘅人）快速理解系統演進脈絡。

---

## [Unreleased] — 待整理到 repo

### 新增
- `kie_client.py` lazy loading：`_get_api_key()` 改為喺 call time 讀取 env，唔再喺 import 時 freeze。支援 `/tmp/.kie_key` fallback。
- `kie_client.py` `poll_zimage` 加入重試邏輯：每個 poll cycle 對 transient network error 重試 3 次，2s backoff。
- Skill pitfall #41：background process stdout 延遲問題同 nohup workaround。
- Skill pitfall #42：Vision 模型 `llava-llama-3-8b` 喺 ollama.com 唔存在，改為 `gemini-3-flash-preview`。
- `kie_prompt_builder.py` 截斷改為按 sentence boundary，唔再喺句子中間切斷角色描述。
- `base.html` 加入 optional CTA block 支援推廣類漫畫（URL、推薦碼、兌換碼）。

### 新增
- `docs/workflow-spec-v0.3.md`：裁切複用策略
  - 一幅主圖透過 CSS `object-position` 裁切出多格漫畫格（零 credit）
  - 5 種裁切格類型：主格 / 特寫格 / 反應格 / 細節格 / 動作格
  - 裁切適用與不適用判斷表
  - 解析度限制規則（目標裁切區域至少佔原圖 25%）
  - 場景群組分析步驟（Phase 0.8 新增）
  - 裁切規劃步驟（Phase 1.7 新增）
  - 裁切格 HTML 生成規範（Phase 3.5 新增）
  - 主圖 prompt 構圖要求（角色間距、大小考慮裁切需求）
  - 新增 3 個待評核問題（#12-#14）
  - 雯雯故事裁切方案範例（6 格 → 4 主圖 + 6 裁切 = 4 credits，省 2）
- `comic-workflow-spec.md`（v0.1）：完整漫畫創作流程規格書
  - Phase 0-4 工作流程定義
  - 分鏡表格式規範
  - 格子大小與情緒強度對應表
  - 鏡頭角度、對白氣泡類型、音效字、漫畫符號規範
  - 鳥山明風格排版設計意圖
  - 7 個待評核設計問題
- `comic-workflow-spec-v0.2.md`：作文分析框架補充
  - 視覺資訊密度分析（7 維度評分，0-14 分制）
  - 三級視覺補完策略（L1 忠實推斷 / L2 合理補完 / L3 創意擴展）
  - 作文三類分類（動作敘事 / 對話敘事 / 抒情議論）
  - 抽象情感視覺化對照表
  - 視覺密度對格子大小、prompt、排版嘅連鎖影響
  - 新增 4 個待評核問題（#8-#11）
- `comic-storyboard-v3.html`：鳥山明風格排版
  - 大小格混雜佈局（取代整齊網格）
  - 粗黑邊框（3px solid #000）
  - 右到左閱讀方向（direction: rtl）
  - 放射狀速度線（repeating-conic-gradient + radial-gradient mask）
  - 鋸齒形怒吼氣泡（clip-path: polygon）
  - 斜切格子效果（clip-path）
  - 跨格音效字（多層 text-shadow 描邊）
  - 結尾漸變黑色覆蓋文字

### 變更
- 無（新檔案）

### 教訓
- **排版 = 故事敘述的一部分**：不能先生成圖片再硬塞排版。分鏡設計（格子大小、排列）本身就是講故事嘅手段，必須在圖片生成之前完成。
- **作文嘅「好段落」≠「好畫面」**：動作描寫豐富嘅段落視覺密度高，但對話密集嘅段落反而畫面最空白。越需要畫面嘅段落（道歉、感悟），作文往往越缺乏視覺線索。
- **Vision 分析工具持續不可用**：llava-llama-3-8b model 404，browser_vision 同 vision_analyze 都用唔到。所有視覺驗證只能靠截圖分享俾用戶睇。

---

## [0.2.0] — 2026-07-07 Prompt 框架系統

### 構思
- 用戶提出：「我們需要畫風和角色樣貌統一，所以需要生成一個 prompt 的框架好讓我們以後為學生製作的漫畫可以有同樣的效果」

### 新增
- **三層 Prompt 框架**：
  - `STYLE_LOCK`（風格鎖定層）— 固定 Ghibli 風兒童插畫描述，每格 prompt 完全相同
  - `CHARACTER_BLOCK`（角色鎖定層）— 精確角色外貌描述，每格重複使用
  - `SCENE_BLOCK`（場景變化層）— 每格唯一不同的場景、動作、情緒
- `comic-prompt-framework.md`：完整框架文檔（13,897 bytes）
- `comic_generator.py`：可重用自動化腳本
  - STORY_CONFIG 結構（title / author / characters / panels）
  - `build_prompt()` 函數組合三層 prompt
  - `submit_generation()` / `poll_result()` / `download_image()` 完整 API 流程
  - `--preview` 模式預覽 prompt（不消耗 credit）
- `comic-storyboard-v2.html`：用新框架生成嘅漫畫排版
- **Skill `comic-storyboard`**：保存到 `~/.hermes/skills/creative/comic-storyboard/`
  - SKILL.md（完整使用說明）
  - scripts/comic_generator.py
  - references/prompt-framework.md
  - templates/comic-template.html

### 變更
- API key 由 hardcoded 改為環境變數 `FLUXAPI_KEY`
- `enableTranslation` 從 `true` 改為 `false`（prompt 已是英文）
- `OUTPUT_DIR` 從 `comic-panels-v2` 改為 `output`（通用化）

### 生成結果
- V2 生成 6 格漫畫，消耗 6 credits
- 總 credit 使用：~13（7 V1 + 6 V2）
- 剩餘：~27 credits

### 教訓
- **Flux Kontext API 的 inputImage 是「編輯現有圖片」，不是「參考角色生成新圖」**。因此角色一致性只能靠精準嘅文字 prompt 鎖定，不能用參考圖。
- **API key 格式唔個個 platform 一樣**：用戶提供嘅 key `3928faa8...` 喺 FAL / HuggingFace / Replicate / Together.ai / SiliconFlow / DeepInfra 等全部 401，最後發現係 fluxapi.ai。API 文檔喺 docs.fluxapi.ai。
- **Credit 珍貴**：用戶提醒「大約只有 40，不要胡亂測試浪費」。之後所有探索性測試改用 `--preview` 模式（0 credit）。

---

## [0.1.0] — 2026-07-07 首次生成與 Git Repo

### 構思
- 用戶提出：「我有一個構思，是利用小學生的作文，以AI創作一個產品出來。目的是帶動孩子的創作和滿足感。」
- 確定方向：生成 storyboard，以漫畫形式出現

### 新增
- **作文分析**：蔡雯雯《一件與好友鬧翻的小事》
  - 6 格分鏡設計：廚房回憶 → 上學路上 → 紅豆散落 → 爭吵 → 道歉 → 和好
- **V1 圖片生成**：用 Flux Kontext Pro 逐格生成
  - 每格獨立 prompt，無統一風格鎖定
  - 消耗 6 credits（+ 1 credit 角色設定圖測試 = 7 total）
- `comic-storyboard.html`（V1）：HTML/CSS 漫畫排版
  - 整齊 2×3 網格排版
  - SVG 手繪角色（因為 image_generate 一開始用唔到）
  - 對白氣泡、旁白框、音效字
- **Git Repo `student-comic-project`**：
  - `README.md`（項目說明 + 路線圖）
  - `.gitignore`（排除 API key、output、暫存檔）
  - `src/comic_generator.py`（API key 改用環境變數）
  - `docs/prompt-framework.md`
  - `examples/wenwen-essay.txt`（原始作文）
  - `examples/wenwen-v1/`（V1 輸出：HTML + 6 張圖 + character_sheet）
  - `examples/wenwen-v2/`（V2 輸出：HTML + 6 張圖）
  - `output/`（未來輸出目錄）
- **Memory 更新**：記錄 fluxapi.ai API 資訊、credit 狀態、框架結構

### 探索過程
- `image_generate` tool 返回 FAL_KEY 未設定錯誤
- 嘗試用 web-design skill 做 SVG 手繪漫畫 → 成功但效果有限
- 用戶提供 Flux API key → 測試多個 platform（FAL/HF/Replicate/Together/DeepInfra/Novita/Segmind/getimg 等）全部 401
- 用戶指出 API 來源：fluxapi.ai
- 確認 API 流程：POST generate → 返回 taskId → GET record-info → 下載圖片

### 教訓
- **先確認 API key 來源再測試**：唔好盲目試多個 platform，問用戶最快。
- **API 文檔要睇清楚**：fluxapi.ai 的 generate 是異步的（返回 taskId，要輪詢），不是同步返回圖片。
- **image_generate tool 依賴 FAL_KEY**：而家 FAL_KEY 入咗 fluxapi.ai 嘅 key，但格式唔 match，所以 image_generate 仍然用唔到。需要直接用 fal_client 或 httpx 調用。

---

## 設計決策記錄

### 決策 #1：用 Flux Kontext Pro 而非 Flux Schnell
- 原因：Kontext Pro 支援 inputImage（圖片編輯）、質素更高
- 代價：可能消耗更多 credit（未確認）
- 日期：2026-07-07

### 決策 #2：純文字 prompt 方案，不用角色設定圖
- 原因：Flux Kontext 的 inputImage 是「編輯模式」不是「參考模式」；生成角色設定圖消耗額外 1 credit 但效果不可靠
- 方案：靠 STYLE_LOCK + CHARACTER_BLOCK 文字鎖定一致性
- 日期：2026-07-07

### 決策 #3：不生成角色設定圖
- 原因：省 credit；文字 prompt 中重複角色描述已能達到合理一致性
- 日期：2026-07-07

### 決策 #4：右到左閱讀方向（日式漫畫）
- 原因：用戶要求接近鳥山明風格
- 待確認：是否適合小學生讀者（待評核問題 #1）
- 日期：2026-07-07

### 決策 #5：分鏡設計必須在圖片生成之前完成
- 原因：排版設計 = 故事敘述的一部分，不能先生成圖片再硬塞排版
- 日期：2026-07-07

### 決策 #6：加入視覺資訊密度分析
- 原因：作文的「好段落」（動作豐富）≠「好畫面」（視覺資訊豐富）。越需要畫面的段落，作文往往越缺乏線索。需要識別缺失並補完。
- 日期：2026-07-07

### 決策 #7：採用裁切複用策略（CSS object-position）
- 原因：用戶提出可重用已生成圖片的局部做特寫格。此方法零 credit、純 CSS、符合真正漫畫家做法。
- 方案：一幅主圖透過 `object-fit:cover` + `object-position` 裁切出多格（主格+特寫格+反應格+細節格）
- 限制：同場景才適用；角色在主圖中需佔 ≥25% 才能裁切；每張主圖最多裁切 2-3 格
- 日期：2026-07-07

---

## 已解決問題

所有 14 個設計問題已經用戶確認（2026-07-07）：

| # | 問題 | 決定 |
|---|------|------|
| 1 | 閱讀方向 | ✅ 左到右（港式繪本/西式漫畫，小學生較易讀） |
| 2 | 分鏡數量 | ✅ 不設限，AI 根據故事內容自然決定 |
| 3 | 旁白方向 | ✅ 橫書為主，標題/感悟用直書 |
| 4 | 角色設定圖 | ✅ 先試文字方案，效果唔好再用設定圖 |
| 5 | 結尾頁 | ✅ 黑底白字獨立頁（電影感） |
| 6 | 音效字語言 | ✅ 中文（啪！爭吵！）— 貼近學生語言 |
| 7 | 間格黑條 | ✅ 加（更像真正漫畫書，增加質感） |
| 8 | L3 創意擴展 | ✅ 允許，低密度段落需要先有足夠畫面 |
| 9 | 純議論段 | ✅ 用意象畫面融入結局格（不獨立成格） |
| 10 | 角色外貌 | ✅ AI 根據名字和語境自動推斷（無需用戶介入） |
| 11 | 低密度段落 | ✅ 不值得消耗 credit，用排版代替（留白+大字+旁白） |
| 12 | 裁切畫質 | ✅ 可接受，裁切嘅自然效果反而有漫畫感 |
| 13 | 主圖構圖 | ✅ 裁切好用優先（角色稍大、間距稍寬） |
| 14 | 同場景合併 | ✅ 合併生成，用裁切分出（省 credit） |

---

## Credit 使用記錄

| 日期 | 用途 | 消耗 | 餘額（估計）|
|------|------|------|------------|
| 2026-07-07 | 測試 API（cat on rainbow） | 1 | ~39 |
| 2026-07-07 | V1 角色設定圖（失敗嘗試相關）| 1 | ~38 |
| 2026-07-07 | V1 生成 6 格漫畫 | 6 | ~32 |
| 2026-07-07 | V2 生成 6 格漫畫（新框架）| 6 | ~27 |
| — | **總計已用** | **14** | **~26** |

注意：角色設定圖嗰 1 credit 係嘗試用 fal_client 直接調用時用咗，最後改用 httpx 直接調 fluxapi.ai。

---

## 檔案清單

### 喺 repo `student-comic-project/` 入面
| 檔案 | 版本 | 說明 |
|------|------|------|
| README.md | v0.1 | 項目說明 + 路線圖 |
| .gitignore | v0.1 | 排除 API key / output / 暫存 |
| src/comic_generator.py | v0.2 | 自動生成腳本（環境變數版）|
| docs/prompt-framework.md | v0.1 | 三層 Prompt 框架文檔 |
| examples/wenwen-essay.txt | v0.1 | 原始作文 |
| examples/wenwen-v1/comic-storyboard.html | v0.1 | V1 排版（整齊網格）|
| examples/wenwen-v1/panels/*.jpg | v0.1 | V1 AI 生成圖片 ×6 + character_sheet |
| examples/wenwen-v2/comic-storyboard.html | v0.2 | V2 排版（同 V1 格式但用新框架圖片）|
| examples/wenwen-v2/panels/*.jpg | v0.2 | V2 AI 生成圖片 ×6 |

### 喺 workspace 但未入 repo
| 檔案 | 說明 |
|------|------|
| comic-workflow-spec.md | v0.1 流程規格書（待入 repo）|
| comic-workflow-spec-v0.2.md | v0.2 補充：作文分析框架（待入 repo）|
| comic-storyboard-v3.html | V3 鳥山明風格排版（待入 repo）|
| comic-storyboard.html | V1 舊排版（workspace 根目錄副本）|
| comic-storyboard-v2.html | V2 排版（workspace 根目錄副本）|
| comic_generator.py | workspace 根目錄副本（有 hardcoded key，唔入 repo）|
| comic-prompt-framework.md | 框架文檔（workspace 根目錄副本）|

### 喺 skill `comic-storyboard`
| 檔案 | 說明 |
|------|------|
| SKILL.md | 完整使用說明 |
| scripts/comic_generator.py | 腳本副本 |
| references/prompt-framework.md | 框架文檔副本 |
| templates/comic-template.html | HTML 排版模板 |