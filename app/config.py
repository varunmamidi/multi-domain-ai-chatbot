import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR=Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY=os.getenv("GROQ_API_KEY")
GROQ_MODEL=os.getenv("GROQ_MODEL")

if not GROQ_API_KEY or not GROQ_API_KEY.strip():
    raise RuntimeError("GROQ_API_KEY is missing. please configure your .env file")

if not GROQ_MODEL or not GROQ_MODEL.strip():
    raise RuntimeError(
        "GROQ_MODEL is missing in .env"
    )

APP_NAME="Multi Domain AI chatbot"

TEMPERATURE=0.2

MAX_MESSAGE_LENGTH=2000

MAX_COMPLETION_TOKENS = 500

REQUEST_TIMEOUT = 30.0

MAX_RETRIES = 2

MAX_CONVERSATION_TURNS = 10

MAX_CONVERSATIONS = 100


# LLM reliability configuration

GROQ_TIMEOUT = 20.0

LLM_TOTAL_TIMEOUT = 60.0

MAX_RETRY_ATTEMPTS = 3

BASE_RETRY_DELAY = 1.0

MAX_RETRY_DELAY = 10.0

MAX_JITTER = 0.5

MAX_RESPONSE_LENGTH = 12000

MAX_CONCURRENT_LLM_REQUESTS = 5