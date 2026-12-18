import os

from dotenv import load_dotenv

load_dotenv()

GATEWAY_URL = os.getenv("GATEWAY_URL", "http://localhost:3000")
FUNCTION_NAME = "support_chat"
FEEDBACK_METRIC = "user_satisfied"

ROUTING_CHOICES = {
    "Auto A/B (50/50)": None,
    "Force Gemini Flash": "gemini_variant",
    "Force Groq GPT-OSS": "groq_variant",
}
