import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.environ["BOT_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
OPENAI_BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")

MONGODB_URI = os.environ["MONGODB_URI"]
FREE_DAILY_LIMIT = 1
# New users get a bigger allowance on the day they first open the bot
FIRST_DAY_FREE_LIMIT = int(os.environ.get("FIRST_DAY_FREE_LIMIT", "3"))
MAX_TEXT_CHARS = 15000  # ~4000 tokens, avoids overly long prompts
AI_MODEL = "gpt-4o-mini"
DATA_FILE = "data/users.json"
PRO_PRICE_STARS = 250  # ~$5 USD per month at Telegram's exchange rate
PRO_PERIOD_DAYS = 30
# Referral: inviter and invitee each get this many days of Pro once the
# invitee finishes their first PDF analysis. Capped per inviter.
REFERRAL_REWARD_DAYS = int(os.environ.get("REFERRAL_REWARD_DAYS", "3"))
REFERRAL_MAX_REWARDS = int(os.environ.get("REFERRAL_MAX_REWARDS", "10"))
# Telegram's published developer payout per Star (USD), used for /stats estimates
STAR_USD_RATE = 0.013
# How long extracted PDF text is kept in MongoDB (default 24h)
SESSION_TTL_SECONDS = int(os.environ.get("SESSION_TTL_SECONDS", "86400"))
# Comma-separated Telegram user IDs allowed to use /stats
ADMIN_IDS = {
    int(x) for x in os.environ.get("ADMIN_IDS", "").replace(" ", "").split(",") if x.isdigit()
}
