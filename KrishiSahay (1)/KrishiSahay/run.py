"""
KrishiSahay – Entry Point
Run: python run.py
"""
import uvicorn
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

if __name__ == "__main__":
    host = os.getenv("APP_HOST", "0.0.0.0")
    port = int(os.getenv("APP_PORT", "8000"))
    debug = os.getenv("APP_DEBUG", "true").lower() == "true"

    print("=" * 55)
    print("  🌾 KrishiSahay – AI Agricultural Assistant")
    print("=" * 55)
    print(f"  🚀 Starting server at http://localhost:{port}")
    print(f"  📖 API docs at  http://localhost:{port}/docs")
    print(f"  🔄 Reload mode: {debug}")
    print("=" * 55)

    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )
