import os
import sys
import subprocess
import time
import threading

def run_fastapi():
    try:
        import uvicorn
        from backend.api import app
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")
    except Exception as e:
        print(f"[FastAPI Error]: {e}")

def main():
    print("=" * 65)
    print("🏛️  CAMPUSNEST 2.0 - Academic Intelligence Platform  🏛️")
    print("    'Your Campus. Your Resources. Your Community.'")
    print("=" * 65)
    
    # 1. Start FastAPI backend service in background thread
    api_thread = threading.Thread(target=run_fastapi, daemon=True)
    api_thread.start()
    print("⚡ [API Service]   FastAPI backend running on http://127.0.0.1:8000")
    print("📖 [API Docs]      Swagger Documentation at http://127.0.0.1:8000/docs")

    time.sleep(1)

    # 2. Launch Streamlit UI
    print("🚀 [Web Interface] Launching CAMPUSNEST 2.0 Streamlit Application...")
    print("🌐 [Web URL]       Access platform at: http://localhost:8501")
    print("=" * 65)
    
    cmd = [sys.executable, "-m", "streamlit", "run", "app.py"]
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n👋 CAMPUSNEST 2.0 server stopped gracefully.")

if __name__ == "__main__":
    main()

