import os
import sys

# Dummy config so modules import without real credentials or network.
os.environ.setdefault("BOT_TOKEN", "123456:TEST")
os.environ.setdefault("OPENAI_API_KEY", "sk-test")
os.environ.setdefault("MONGODB_URI", "mongodb://localhost:1/?serverSelectionTimeoutMS=100")
os.environ.setdefault("ADMIN_IDS", "42, 7")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import mongomock  # noqa: E402
import pytest  # noqa: E402


@pytest.fixture()
def users_mod():
    import users
    users.use_database(mongomock.MongoClient()["neuranote_test"])
    return users
