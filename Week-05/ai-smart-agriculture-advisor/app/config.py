import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class to manage all API keys and settings"""

    # Google Gemini API
    GOOGLE_GEMINI_API_KEY = os.getenv("GOOGLE_GEMINI_API_KEY")

    # Sentinel Hub / Copernicus
    SENTINEL_CLIENT_ID = os.getenv("SENTINEL_CLIENT_ID")
    SENTINEL_CLIENT_SECRET = os.getenv("SENTINEL_CLIENT_SECRET")

    # OpenWeather API
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

    # n8n Webhook
    N8N_WEBHOOK_URL = os.getenv(
        "N8N_WEBHOOK_URL",
        "http://localhost:5678/webhook/agriculture"
    )

    # Application Settings
    APP_NAME = "AI Smart Agriculture Advisor"
    APP_VERSION = "1.0.0"

    @classmethod
    def validate(cls):
        """Check if all required API keys are set"""

        required_keys = [
            "GOOGLE_GEMINI_API_KEY",
            "SENTINEL_CLIENT_ID",
            "SENTINEL_CLIENT_SECRET",
            "OPENWEATHER_API_KEY"
        ]

        missing = [key for key in required_keys if not getattr(cls, key)]

        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}"
            )

        return True