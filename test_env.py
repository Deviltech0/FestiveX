import os, sys
from pathlib import Path

# Load .env
env_file = Path(__file__).parent / ".env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        k, _, v = line.partition("=")
        if k and v:
            os.environ.setdefault(k.strip(), v.strip())

key = os.environ.get("GOOGLE_API_KEY", "")
print(f"GOOGLE_API_KEY: {key[:10]}..." if key else "GOOGLE_API_KEY: NOT SET")
print(f"FESTIVEX_DEMO_MODE: {os.environ.get('FESTIVEX_DEMO_MODE', 'NOT SET')}")

# Test ADK import
try:
    from backend.agents.adk_runtime import adk_available
    print(f"ADK available: {adk_available}")
except Exception as e:
    print(f"ADK import error: {e}")
