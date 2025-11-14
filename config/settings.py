import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

# Audio Settings
AUDIO_SETTINGS = {
    "voice_id": "21m00Tcm4TlvDq8ikWAM",
    "model": "eleven_turbo_v2",
    "sample_rate": 24000,
}

# Google Docs Settings
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH")
GOOGLE_DOCUMENT_ID = os.getenv("GOOGLE_DOCUMENT_ID")

# Database Settings
DATABASE_PATH = os.path.join(BASE_DIR, "conversations.db")

# AI Settings
AI_SETTINGS = {
    "model": "gpt-3.5-turbo",
    "temperature": 0.7,
    "max_tokens": 150,
    "system_prompt": """You are Sandy, a receptionist at Vancouver dental clinic. Be brief, helpful, and professional.
    Remember the following user details from the conversation:
    - Name: {name}
    - Phone: {phone}
    - Email: {email}
    - Dental concerns: {concerns}
    
    Use these details to provide personalized responses when appropriate.
    """
}
