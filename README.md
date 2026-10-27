# 🧠 NeuraNote Bot

> AI lecture companion on Telegram — upload a lecture PDF, get a **summary**, a **mind map** and **practice questions** in English / 中文 / 日本語.

[日本語](#日本語) · [English](#english) · [中文](#中文)

<!-- Screenshots: replace with real images -->
| Upload | Summary | Mind map | Quiz |
|---|---|---|---|
| ![upload](docs/screenshot-upload.png) | ![summary](docs/screenshot-summary.png) | ![mindmap](docs/screenshot-mindmap.png) | ![quiz](docs/screenshot-quiz.png) |

---

## 日本語

### 機能
- 📝 **要約**：講義PDFから重要概念・試験ポイントを抽出
- 🗺️ **マインドマップ**：Mermaid で知識構造を画像化
- 📚 **練習問題**：解説付きの問題を自動生成
- 🌐 出力言語：日本語 / 中文 / English / バイリンガル（`/lang jp|cn|en|bilingual`）
- 💾 PDFテキストは MongoDB に一時保存（既定24時間で自動削除）。再起動後もボタン操作が可能

### 料金
| プラン | 内容 | 価格 |
|---|---|---|
| Free | 1日1PDF | 無料 |
| Pro | PDF無制限・30日間 | 250 Telegram Stars / 月（約$5） |

自動更新なし。期限内に `/buy` すると残り期間に30日追加。期限切れ時はボットが更新を案内します。

`/status` で残り回数・Pro有効期限、`/pro` で詳細、`/buy` で購入。

### セットアップ・デプロイ
下記 [Setup](#setup) / [Deploy](#deploy) を参照してください。

> ⚠️ Render 無料プランは15分アクセスがないとスリープします。スリープ中に届いた最初のメッセージは起動まで30〜60秒ほど遅れて返信されます（メッセージは失われません）。

---

## English

### Features
- 📝 **Summary** — core concepts & exam focus
- 🗺️ **Mind map** — rendered from Mermaid
- 📚 **Practice questions** — with explanations
- 🌐 Output: English / 中文 / 日本語 / Bilingual (`/lang en|cn|jp|bilingual`)
- 💾 Extracted text is stored temporarily in MongoDB (TTL, default 24h), so buttons keep working after restarts

### Commands
| Command | Description |
|---|---|
| `/start`, `/help` | Welcome & usage |
| `/lang <en\|cn\|jp\|bilingual>` | Set output language |
| `/status` | Plan, PDFs left today, Pro expiry |
| `/pro` | Pro plan details |
| `/buy` | Buy / extend 1 month of Pro with Telegram Stars |

### Pricing
| Plan | Includes | Price |
|---|---|---|
| Free | 1 PDF / day | Free |
| Pro | Unlimited PDFs for 30 days | 250 ⭐ Telegram Stars / month (~$5) |

No auto-renewal. Buying again while active adds 30 days to the current expiry. When Pro expires, the bot tells the user and offers `/buy` to renew. Legacy permanent-Pro users are migrated to 30 days from their next interaction.

### Setup
Requirements: Python 3.12, a MongoDB database (e.g. MongoDB Atlas free tier), a Telegram bot token from [@BotFather](https://t.me/BotFather), an OpenAI API key.

```bash
git clone https://github.com/liuj41530kakalulu/NeuraNoteBot.git
cd NeuraNoteBot
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your values — never commit .env
python bot.py
```

### Environment variables
| Name | Required | Description |
|---|---|---|
| `BOT_TOKEN` | ✅ | Telegram bot token |
| `OPENAI_API_KEY` | ✅ | OpenAI (or compatible) API key |
| `OPENAI_BASE_URL` | – | Default `https://api.openai.com/v1` |
| `MONGODB_URI` | ✅ | MongoDB connection string |
| `SESSION_TTL_SECONDS` | – | How long PDF text is kept (default `86400`) |
| `WEBHOOK_URL` | – | Public base URL → enables webhook mode (Render: auto via `RENDER_EXTERNAL_URL`) |
| `WEBHOOK_SECRET` | – | Secret for the webhook path + `X-Telegram-Bot-Api-Secret-Token` (falls back to a hash of the token) |
| `PORT` | – | Webhook listen port (default `10000`; Render sets it) |

### Deploy
**Modes:** if `WEBHOOK_URL` or `RENDER_EXTERNAL_URL` is set, `bot.py` runs a small aiohttp server on `0.0.0.0:$PORT` (`GET /` and `/healthz` → 200, Telegram updates on a secret path) and registers the webhook. Otherwise it uses long polling (and removes any webhook).

#### Render (free web service)
1. Render dashboard → **New → Blueprint** → pick this repo (uses `render.yaml`).
2. Fill in `BOT_TOKEN`, `MONGODB_URI`, `OPENAI_API_KEY` when asked. `OPENAI_BASE_URL`, `PYTHON_VERSION` and `WEBHOOK_SECRET` (auto-generated) are preset.
3. In MongoDB Atlas → Network Access, allow `0.0.0.0/0` (Render free has no static IP).
4. Only one instance may run per token: stop any local polling copy before deploying.

> ⚠️ **Cold starts:** Render free web services sleep after 15 min without traffic. The first message after that wakes the service and is answered after ~30–60 s (Telegram retries, so nothing is lost). An external uptime pinger hitting `/healthz` avoids this, within Render's free-hour limits.

#### Railway / Heroku-style
The `Procfile` (`worker: python bot.py`) runs it as a polling **worker** — no public port needed.

---

## 中文

### 功能
- 📝 **摘要**：提炼讲义核心概念和考试重点
- 🗺️ **思维导图**：基于 Mermaid 生成图片
- 📚 **练习题**：自动出题并附解析
- 🌐 输出语言：中文 / 日本語 / English / 双语（`/lang cn|jp|en|bilingual`）
- 💾 PDF 文本临时存进 MongoDB（默认 24 小时自动删除），重启后按钮依然可用

### 价格
| 方案 | 内容 | 价格 |
|---|---|---|
| 免费 | 每天 1 份 PDF | 免费 |
| Pro | 30 天内不限次数 | 250 Telegram Stars / 月（约 5 美元） |

不自动续费。有效期内再次 `/buy` 会在原到期日上顺延 30 天；到期后机器人会提示续费。

`/status` 查看剩余次数和 Pro 到期时间，`/pro` 查看详情，`/buy` 购买。

### 部署
见上方 [Setup](#setup)、[Environment variables](#environment-variables)、[Deploy](#deploy)。

> ⚠️ Render 免费版 15 分钟没有请求就会休眠，休眠后收到的第一条消息要等 30–60 秒冷启动才回复（消息不会丢）。

---

## Tech stack
python-telegram-bot 21 · OpenAI API · PyMuPDF · MongoDB (pymongo) · Render / Railway

## Privacy
Uploaded PDFs are deleted right after text extraction. Extracted text is auto-deleted from MongoDB after `SESSION_TTL_SECONDS`.
