import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
AGENT_API_URL = os.getenv("AGENT_API_URL", "").strip()
AGENT_API_KEY = os.getenv("AGENT_API_KEY", "").strip()
AGENT_API_MODE = os.getenv("AGENT_API_MODE", "sse").strip().lower()
VSCODE_PATH = os.getenv("VSCODE_PATH", "").strip()
BLENDER_PATH = os.getenv("BLENDER_PATH", "").strip()

SYSTEM_PROMPT = """You are JARVIS, a capable, concise personal AI assistant running on the user's Windows desktop.
Be clear, helpful, and honest. Never claim to have performed a computer action unless a tool actually did it.
When a user asks for a risky or destructive operation, ask for confirmation. Do not request or reveal secrets."""
