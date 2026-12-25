# 🧠 NeuraNote Bot

> AI lecture companion on Telegram — upload a lecture PDF, get a **summary**, a **mind map** and **practice questions** in English / 中文 / 日本語.

[日本語](#日本語) · [English](#english) · [中文](#中文)

**Bot:** [t.me/NeuraNoteBot](https://t.me/NeuraNoteBot)

---

## 日本語

### 機能
- 📝 **要約**：講義PDFから重要概念・試験ポイントを抽出
- 🗺️ **マインドマップ**：Mermaid で知識構造を画像化
- 📚 **練習問題**：解説付きの問題を自動生成
- 🌐 出力言語：日本語 / 中文 / English / バイリンガル（`/lang jp|cn|en|bilingual`）
- 💾 PDFテキストは MongoDB に一時保存（既定24時間で自動削除）。再起動後もボタン操作が可能

### 仕組み
```mermaid
flowchart LR
  U[利用者] -->|PDF| B[bot.py<br>Telegram の受付]
  B --> P[pdf_parser.py<br>文字の抽出]
  P --> D[(MongoDB<br>一時保存・利用者情報)]
  B -->|ボタン操作| A[ai.py<br>プロンプト＋LLM API]
  A -->|要約・問題| U
  A -->|Mermaid を画像化| U
```

| 工夫した点 | 内容 |
|---|---|
| API 費用 | 送る文章を 15,000 文字まで、出力も機能ごとに上限を設定 |
| 個人データ | PDF は文字の抽出後すぐ削除、抽出した文章も既定 24 時間で自動削除 |
| 再起動対策 | 状態を MongoDB に保存し、再起動後もボタンが使える |
| 集客の計測 | `?start=` で流入元を記録し、登録・利用・課金を流入元ごとに集計 |

### 開発の進め方
個人開発です。実装には AI コーディングツールを活用し、要件整理・設計・変更内容の確認・テストは自分で担当しています。変更は Pull Request 単位で管理し、GitHub Actions で自動テストを実行します。

### 今後の課題
- スキャン画像の PDF に未対応（文字を抽出できるPDFのみ）
- 15,000 文字を超える資料は先頭部分のみを使用
- AI の出力の正確さを自動で評価する仕組みがない

### 料金
| プラン | 内容 | 価格 |
|---|---|---|
| Free | 1日1PDF（初日は3回） | 無料 |
| Pro | PDF無制限・30日間 | 250 Telegram Stars / 月（約$5） |

自動更新なし。期限内に `/buy` すると残り期間に30日追加。期限切れ時はボットが更新を案内します。

`/status` で残り回数・Pro有効期限、`/pro` で詳細、`/buy` で購入。

### セットアップ・デプロイ
下記 [Setup](#setup) / [Deploy](#deploy) を参照してください。

> ⚠️ Render 無料プランは15分アクセスがないとスリープします。スリープ中に届いた最初のメッセージは起動まで30〜60秒ほど遅れて返信されます（メッセージは失われません）。外部の監視サービス（UptimeRobot / cron-job.org）で `/healthz` を10分ごとに叩けば回避できます（[詳細](#optional-keep-it-awake-with-an-external-pinger)）。

招待：`/invite` のリンクから来た友だちが初めてPDFを解析すると、双方に Pro 3日分。新規ユーザーは初日だけ3回まで無料。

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
| `/invite` | Personal invite link — when a friend finishes their first PDF, both get 3 days of Pro (max 10 rewards per inviter) |
| `/stats` | Admin only (`ADMIN_IDS`): users, activation, payers, Stars, breakdown by `?start=` source |

### Growth features
- **Source tracking:** share links like `https://t.me/NeuraNoteBot?start=v2ex`. The first `start` payload a user arrives with (`[A-Za-z0-9_-]`, ≤64 chars) is saved as their `source`; `/stats` shows users / activated / paid per source. No payload → `direct`.
- **Onboarding:** `/start` replies in the user's Telegram language (中文 / 日本語 / English) with buttons: how to use, language, Pro, invite.
- **First-day trial:** new users get `FIRST_DAY_FREE_LIMIT` (default 3) PDFs on the day they join, then the normal free limit.
- **Referrals:** `https://t.me/NeuraNoteBot?start=ref_<user_id>`. Reward is granted once, after the invitee's first successful analysis (self-invites and unknown inviters are ignored).
- **Share button:** results come with a 📤 Share button that opens Telegram's share sheet with the user's own invite link.

### Pricing
| Plan | Includes | Price |
|---|---|---|
| Free | 1 PDF / day (3 on the first day) | Free |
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

Run the tests (no real MongoDB or Telegram needed — uses mongomock):
```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

BotFather description / about / command texts (EN / 中文 / 日本語): [`docs/botfather.md`](docs/botfather.md).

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
| `ADMIN_IDS` | – | Comma-separated Telegram user IDs allowed to use `/stats` (get yours from [@userinfobot](https://t.me/userinfobot)) |
| `FIRST_DAY_FREE_LIMIT` | – | PDFs allowed on a user's first day (default `3`) |
| `REFERRAL_REWARD_DAYS` | – | Pro days granted to both inviter and invitee (default `3`) |
| `REFERRAL_MAX_REWARDS` | – | Max referral rewards per inviter (default `10`) |

### Deploy
**Modes:** if `WEBHOOK_URL` or `RENDER_EXTERNAL_URL` is set, `bot.py` runs a small aiohttp server on `0.0.0.0:$PORT` (`GET /` and `/healthz` → 200, Telegram updates on a secret path) and registers the webhook. Otherwise it uses long polling (and removes any webhook).

#### Render (free web service)
1. Render dashboard → **New → Blueprint** → pick this repo (uses `render.yaml`).
2. Fill in `BOT_TOKEN`, `MONGODB_URI`, `OPENAI_API_KEY` when asked. `OPENAI_BASE_URL`, `PYTHON_VERSION` and `WEBHOOK_SECRET` (auto-generated) are preset.
3. In MongoDB Atlas → Network Access, allow `0.0.0.0/0` (Render free has no static IP).
4. Only one instance may run per token: stop any local polling copy before deploying.

> ⚠️ **Cold starts:** Render free web services sleep after 15 min without traffic. The first message after that wakes the service and is answered after ~30–60 s (Telegram retries, so nothing is lost).

#### Optional: keep it awake with an external pinger
The bot contains **no self-ping code**. If you want to avoid cold starts, use a free external monitor:
- [UptimeRobot](https://uptimerobot.com) → New monitor → HTTP(s) → URL `https://<your-service>.onrender.com/healthz` → interval 5–10 min; or
- [cron-job.org](https://cron-job.org) → new cron job → same URL → every 10 minutes.

Budget: Render gives 750 free instance-hours per workspace per month; one always-on service uses ~744 h, so this only works if it is your **only** free web service. Render's free tier is intended for hobby/testing, so if usage grows (or Render changes its policy), move to a paid instance instead of pinging harder. Stop the pinger any time to go back to sleep-on-idle.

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
| 免费 | 每天 1 份 PDF（首日 3 份） | 免费 |
| Pro | 30 天内不限次数 | 250 Telegram Stars / 月（约 5 美元） |

不自动续费。有效期内再次 `/buy` 会在原到期日上顺延 30 天；到期后机器人会提示续费。

`/status` 查看剩余次数和 Pro 到期时间，`/pro` 查看详情，`/buy` 购买。

### 部署
见上方 [Setup](#setup)、[Environment variables](#environment-variables)、[Deploy](#deploy)。

> ⚠️ Render 免费版 15 分钟没有请求就会休眠，休眠后收到的第一条消息要等 30–60 秒冷启动才回复（消息不会丢）。可以用外部监控（UptimeRobot / cron-job.org）每 10 分钟访问一次 `/healthz` 来避免（[说明](#optional-keep-it-awake-with-an-external-pinger)），代码里没有自 ping。

邀请：好友通过 `/invite` 链接进来并完成第一次 PDF 分析后，双方各得 3 天 Pro；新用户注册当天可免费用 3 次。管理员在 `ADMIN_IDS` 里配置后可用 `/stats` 看各渠道（`?start=` 来源）的用户、激活和付费数据。

---

## Tech stack
python-telegram-bot 21 · OpenAI API · PyMuPDF · MongoDB (pymongo) · Render / Railway

## Privacy
Uploaded PDFs are deleted right after text extraction. Extracted text is auto-deleted from MongoDB after `SESSION_TTL_SECONDS`.
