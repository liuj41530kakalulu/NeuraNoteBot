# BotFather texts for @NeuraNoteBot

Paste these in [@BotFather](https://t.me/BotFather) → `/mybots` → @NeuraNoteBot → **Edit Bot**.
Telegram shows the language version matching the user's app language
(BotFather lets you set the default text; per-language versions can be set via the Bot API
methods `setMyDescription` / `setMyShortDescription` with `language_code` = `zh` / `ja`).

Limits: **Description** ≤ 512 chars (shown on the empty chat screen before /start),
**About / short description** ≤ 120 chars (shown on the profile and in shared links).

---

## Description (Edit Description)

### English (default)
```
🧠 NeuraNote turns lecture PDFs into study material in seconds.

📤 Send a PDF (slides, handouts, papers)
📝 Get a summary of key concepts & exam points
🗺️ A mind map image of the whole lecture
📚 Practice questions with explanations

Output in English, 中文, 日本語 or bilingual.
Free: 3 PDFs on your first day, then 1 per day.
Pro: unlimited for 30 days, 250 ⭐ Stars, no auto-renewal.
Invite a friend with /invite — you both get 3 days of Pro.
```

### 中文 (zh)
```
🧠 NeuraNote：把课件 PDF 秒变复习资料。

📤 发送 PDF（课件、讲义、论文）
📝 生成重点概念 + 考点摘要
🗺️ 整节课的思维导图图片
📚 带解析的练习题

支持中文、日本語、English 或双语输出。
免费：注册当天 3 次，之后每天 1 次。
Pro：30 天不限次数，250 ⭐ Stars，不自动续费。
用 /invite 邀请好友，双方各得 3 天 Pro。
```

### 日本語 (ja)
```
🧠 NeuraNote は講義PDFを数秒で復習ノートに変えます。

📤 PDF（スライド・レジュメ・論文）を送るだけ
📝 重要概念と試験ポイントの要約
🗺️ 講義全体のマインドマップ画像
📚 解説付きの練習問題

出力：日本語・中文・English・バイリンガル
無料：初日は3回、その後は1日1回
Pro：30日間無制限・250 ⭐ Stars・自動更新なし
/invite で友だちを招待すると、双方に Pro 3日分。
```

---

## About (Edit About) — ≤ 120 chars

- **English:** `Send a lecture PDF → summary, mind map & practice questions. EN / 中文 / 日本語. Free daily use.`
- **中文:** `发课件 PDF，秒出摘要、思维导图和练习题。支持中/日/英，每天免费使用。`
- **日本語:** `講義PDFを送るだけで要約・マインドマップ・練習問題。日本語/中文/English対応、毎日無料。`

---

## Commands (Edit Commands)

The bot also publishes these automatically at startup via `setMyCommands`
(default + `zh` + `ja`), so this step is optional. Paste into BotFather as-is:

```
start - Welcome & how to use
lang - Output language: en / cn / jp / bilingual
status - Your plan and PDFs left today
invite - Invite friends, both get free Pro days
pro - Pro plan details
buy - Buy 30 days of Pro with Telegram Stars
help - Help
```

`/stats` is admin-only (see `ADMIN_IDS`) and intentionally **not** listed.

---

## Links to use in promotion

Each channel gets its own `start` payload so `/stats` can tell them apart:

| Channel | Link |
|---|---|
| V2EX | `https://t.me/NeuraNoteBot?start=v2ex` |
| X (Japanese) | `https://t.me/NeuraNoteBot?start=x_jp` |
| X (Chinese) | `https://t.me/NeuraNoteBot?start=x_cn` |
| Reddit | `https://t.me/NeuraNoteBot?start=reddit` |
| 小红书 | `https://t.me/NeuraNoteBot?start=xhs` |
| Telegram groups | `https://t.me/NeuraNoteBot?start=tg_group` |
| Bot directories | `https://t.me/NeuraNoteBot?start=dir_<name>` |
