import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.environ["BOT_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]
OPENAI_BASE_URL = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")

MONGODB_URI = os.environ["MONGODB_URI"]
FREE_DAILY_LIMIT = 1
MAX_TEXT_CHARS = 15000  # ~4000 tokens, avoids overly long prompts
AI_MODEL = "gpt-4o-mini"
DATA_FILE = "data/users.json"
PRO_PRICE_STARS = 250  # ~$5 USD per month at Telegram's exchange rate
PRO_PERIOD_DAYS = 30
# How long extracted PDF text is kept in MongoDB (default 24h)
SESSION_TTL_SECONDS = int(os.environ.get("SESSION_TTL_SECONDS", "86400"))
