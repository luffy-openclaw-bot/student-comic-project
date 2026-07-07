# Comic Storyboard Prompt Framework
# 漫畫分鏡 Prompt 框架系統
#
# 用途：將小學生作文轉化為畫風統一的 AI 漪畫
# API: fluxapi.ai (Flux Kontext Pro)
# Credit 用量：每篇作文 = 分鏡數量（通常 4-6 格 = 4-6 credits）
# 不需要額外 credit 做角色設定圖（純文字 prompt 方案）

═══════════════════════════════════════════════════
## 核心原理
═══════════════════════════════════════════════════

Flux Kontext API 的 inputImage 是用於「編輯現有圖片」，不是「參考角色生成新圖」。
因此角色一致性靠以下方式實現：

1. **STYLE_LOCK** — 固定風格描述，每格 prompt 完全相同，一個字不改
2. **CHARACTER_BLOCK** — 角色外貌描述，每格 prompt 中重複出現，完全相同
3. **SCENE_BLOCK** — 只有場景、動作、情緒部分每格不同

prompt 結構 = STYLE_LOCK + CHARACTER_BLOCK + SCENE_BLOCK

這樣 Flux 模型每次生成時都會看到相同的風格+角色描述，
從而最大程度保持畫風和角色外觀一致。

═══════════════════════════════════════════════════
## 1. STYLE_LOCK — 風格鎖定層（永不改變）
═══════════════════════════════════════════════════

以下文字塊必須原封不動出現在每個 prompt 開頭：

--- STYLE_LOCK START ---
Children's educational manga illustration. Clean line art with soft cel-shading. Warm gentle color palette with soft pastels and warm golden undertones. Ghibli-inspired children's book illustration aesthetic. Simplified friendly character proportions: large expressive eyes, round soft faces, small bodies. Soft diffused lighting with gentle shadows. Moderate background detail that sets the scene without overpowering characters. NO text, NO speech bubbles, NO comic panels, NO words in the image. Single standalone illustration only, not a grid. Digital painting with smooth gradients, no harsh edges. Warm nostalgic color grading throughout.
--- STYLE_LOCK END ---

注意事項：
- 這段文字經過精心設計，不要修改任何詞彙
- "NO text" 確保畫面乾淨，對白由後期排版加上
- "Ghibli-inspired" 給出明確的風格方向
- "cel-shading" 確保著色風格統一

═══════════════════════════════════════════════════
## 2. CHARACTER_BLOCK — 角色鎖定層
═══════════════════════════════════════════════════

### 規則

每個故事的角色描述在一次生成中固定不變。
角色描述必須包含以下要素，缺一不可：

- 種族/民族（例如 Chinese）
- 年齡（例如 10-year-old）
- 性別（girl/boy）
- 髮型 + 髮色（要具體：short black bob hair with straight bangs）
- 臉型 + 眼睛（round face with large brown eyes）
- 服裝（每件衣物顏色要明確）
- 體型特徵（small slim build / slightly taller）

### 角色描述模板

{NAME} is a {AGE}-year-old {ETHNICITY} {GENDER} with {HAIR_STYLE_AND_COLOR}, {FACE_DESCRIPTION}, {EYE_DESCRIPTION}, wearing {CLOTHING_ITEM_BY_ITEM}, {BODY_TYPE}. {PERSONALITY_TRAIT} appearance.

### 範例（雯雯的故事）

雯雯:
Wenwen is a 10-year-old Chinese girl with short black bob hair with straight bangs, round soft face, large bright brown eyes, wearing a white short-sleeve shirt with blue collar trim and a blue pleated skirt, small slim build. Gentle quiet appearance.

小玲:
Xiaoling is a 10-year-old Chinese girl with medium-length brown hair tied in two small ponytails with red hair ties, oval face, large black eyes, wearing a green polo shirt and navy blue shorts, slightly taller than Wenwen. Cheerful lively appearance.

### 每格 prompt 中的角色描述

重要：即使某格只出現一個角色，也要完整描述該角色的所有特徵。
如果兩個角色都出現，兩個描述都要包含，順序固定（主角在前）。

═══════════════════════════════════════════════════
## 3. SCENE_BLOCK — 場景變化層
═══════════════════════════════════════════════════

這是每格唯一不同的部分。包含：

### 場景描述模板

Scene: {ONE_SENTENCE_SCENE_DESCRIPTION}. {CHARACTERS_PRESENT} are {DOING_WHAT}. {EMOTIONAL_TONE}. {CAMERA_SHOT_TYPE}. {SETTING_DETAILS}.

### 各要素說明

{ONE_SENTENCE_SCENE_DESCRIPTION}:
  一句話描述畫面發生什麼事。
  例: "A girl stands in a cozy kitchen watching her mother stir red bean soup"

{CHARACTERS_PRESENT}:
  出場角色的名字（注意：這裡只用名字，完整描述在 CHARACTER_BLOCK）
  例: "Wenwen" 或 "Wenwen and Xiaoling"

{DOING_WHAT}:
  具體動作描述
  例: "standing still with a nostalgic daydreaming expression, looking toward the stove"
  例: "facing each other angrily, Wenwen pointing her finger, Xiaoling raising both hands defensively"

{EMOTIONAL_TONE}:
  情緒氛圍，1-3 個形容詞
  例: "Warm and nostalgic"
  例: "Tense and dramatic"
  例: "Joyful and heartwarming"

{CAMERA_SHOT_TYPE}:
  鏡頭角度
  選項: "medium shot" | "close-up" | "wide shot" | "dynamic medium shot from slightly below" | "medium shot from the side"

{SETTING_DETAILS}:
  場景環境細節
  例: "Cozy kitchen interior with warm yellow lighting, a stove with a steaming pot, afternoon sunlight through a window"
  例: "School classroom doorway, linoleum floor, red beans scattered everywhere on the ground"

### 完整 prompt 組合範例（Panel 1 — 廚房回憶）

STYLE_LOCK + CHARACTER_BLOCK + SCENE_BLOCK =
"""
Children's educational manga illustration. Clean line art with soft cel-shading. Warm gentle color palette with soft pastels and warm golden undertones. Ghibli-inspired children's book illustration aesthetic. Simplified friendly character proportions: large expressive eyes, round soft faces, small bodies. Soft diffused lighting with gentle shadows. Moderate background detail that sets the scene without overpowering characters. NO text, NO speech bubbles, NO comic panels, NO words in the image. Single standalone illustration only, not a grid. Digital painting with smooth gradients, no harsh edges. Warm nostalgic color grading throughout.

Wenwen is a 10-year-old Chinese girl with short black bob hair with straight bangs, round soft face, large bright brown eyes, wearing a white short-sleeve shirt with blue collar trim and a blue pleated skirt, small slim build. Gentle quiet appearance. Mother is a 40-year-old Chinese woman with long black hair tied in a ponytail, seen from behind, wearing a pink apron over casual home clothes.

Scene: A girl stands in a cozy kitchen watching her mother stir red bean soup on the stove. Wenwen is standing still with a nostalgic daydreaming expression, looking toward the steaming pot. Warm and nostalgic. Medium shot from the side. Cozy kitchen interior with warm yellow lighting, a stove with a steaming pot, afternoon sunlight through a window.
"""

═══════════════════════════════════════════════════
## 4. 分鏡設計指南
═══════════════════════════════════════════════════

### 從作文提取分鏡的規則

1. **開頭格**：故事的起點/觸發點（通常是回憶或場景設定）
2. **發展格**：1-2 格，鋪墊情節
3. **高潮格**：衝突/事件發生（最戲劇化的一格）
4. **轉折格**：情緒轉變/反思
5. **結局格**：和解/感悟/成長

### 分鏡數量建議

| 故事長度 | 分鏡數 | Credit 用量 |
|----------|--------|-------------|
| 短文（100-200字） | 4 格 | 4 credits |
| 中等（200-400字） | 5-6 格 | 5-6 credits |
| 長文（400+字） | 6-8 格 | 6-8 credits |

### 每格必須有的元素

- 1-3 個角色（不要太多，會影響畫質）
- 明確的動作（不要靜態站立，要有故事性動作）
- 情緒標記（影響畫面氛圍和角色表情）
- 場景細節（時間、地點、光線）

═══════════════════════════════════════════════════
## 5. 完整工作流程
═══════════════════════════════════════════════════

### Phase 1: 故事分析（不消耗 credit）
1. 讀取學生作文
2. 提取所有角色 + 寫 CHARACTER_BLOCK
3. 拆解故事為 N 格分鏡
4. 每格寫 SCENE_BLOCK
5. 組合完整 prompt（STYLE_LOCK + CHARACTER_BLOCK + SCENE_BLOCK）

### Phase 2: 批量提交生成（消耗 N credits）
1. 逐格提交到 Flux API
2. 每格之間隔 1 秒（避免 rate limit）
3. 收集所有 taskId

### Phase 3: 輪詢下載（不消耗 credit）
1. 每 5 秒查詢一次結果
2. 完成的立即下載到本地
3. 全部完成後進入排版

### Phase 4: 排版組合（不消耗 credit）
1. 用 HTML/CSS 排版漫畫版面
2. 加對白氣泡、旁白框、音效字
3. 對白取自原文，保留學生用字
4. 輸出完整漫畫頁（HTML + 可截圖）

### Credit 總用量

每篇作文 = 分鏡數 = 通常 4-6 credits
不生成角色設定圖（純文字方案最省 credit）

═══════════════════════════════════════════════════
## 6. API 調用規格
═══════════════════════════════════════════════════

### 提交生成任務

POST https://api.fluxapi.ai/api/v1/flux/kontext/generate
Header: Authorization: Bearer {API_KEY}
Header: Content-Type: application/json

Body:
{
  "prompt": "{完整組合的 prompt}",
  "enableTranslation": false,
  "aspectRatio": "1:1",
  "outputFormat": "jpeg",
  "promptUpsampling": false,
  "model": "flux-kontext-pro",
  "safetyTolerance": 2
}

注意：
- enableTranslation: false（prompt 已經是英文，不需要翻譯）
- aspectRatio: "1:1"（正方形，最適合漫畫格）
- safetyTolerance: 2（適合兒童內容）

### 查詢結果

GET https://api.fluxapi.ai/api/v1/flux/kontext/record-info?taskId={TASK_ID}
Header: Authorization: Bearer {API_KEY}

### 回應狀態

successFlag:
  0 = GENERATING（繼續等）
  1 = SUCCESS（完成，取 resultImageUrl）
  2 = CREATE_TASK_FAILED
  3 = GENERATE_FAILED

### 圖片有效期

生成的圖片 URL 有效 14 天，必須及時下載保存。

═══════════════════════════════════════════════════
## 7. 進階：提升一致性的技巧
═══════════════════════════════════════════════════

### 技巧 1：角色描述越具體越好

❌ 不好的描述: "a young girl"
✅ 好的描述: "10-year-old Chinese girl with short black bob hair with straight bangs"

### 技巧 2：服裝在整篇故事中保持一致

如果故事中角色換了衣服（例如從校服換成便服），
要明確寫出換裝後的完整描述，但髮型臉型不能變。

### 技巧 3：用顏色詞彙錨定

在 STYLE_LOCK 中已經用了 "warm golden undertones" 和 "soft pastels"，
這些顏色詞彙會在每格中重複出現，幫助模型保持色調一致。

### 技巧 4：避免角色數量過多

每格最多 2-3 個角色。太多角色會導致：
- 畫質下降
- 角色外貌混淆
- 動作不明確

### 技巧 5：背景描述要具體但適度

❌ 太模糊: "in a room"
❌ 太詳細: "in a room with a brown wooden table with 4 legs and 3 chairs and a window with white curtains..."
✅ 適度: "in a cozy kitchen with warm lighting and a steaming pot on the stove"

### 技巧 6：如果一致性仍不夠好

可以考慮用 inputImage 功能（消耗 1 額外 credit）：
- 先生成一張角色設定圖（1 credit）
- 之後每格用 inputImage 傳入角色圖做編輯模式生成
- 但注意：這會把每格變成「編輯模式」，可能產生非預期效果
- 建議先用純文字方案，如果效果不滿意再嘗試

═══════════════════════════════════════════════════
## 8. 排版規格
═══════════════════════════════════════════════════

### 漫畫版面 HTML 結構

- 標題：故事標題 + 學生姓名 + 班級
- 2 列網格排版
- 每格：AI 圖片 + 旁白框 + 對白氣泡 + 音效字 + 底部 caption
- 高潮格可跨兩列（wide panel）
- 結尾：故事感悟文字
- 底部：AI 創作標籤

### 對白/旁白來源

- 旁白框：從作文中提取關鍵句子，精簡為 1-2 行
- 對白氣泡：直接使用作文中的對話原文
- 音效字：根據畫面內容添加（啪！砰！嗚...）
- 所有文字保留學生原本的用字和語氣

### 字體

- 標題：ZCOOL KuaiLe（活潑手寫風格）
- 內文：Noto Sans TC（清晰易讀）