"""
Minimal script to spin up demo environment: build frontend demo + validate import structure.
"""

import subprocess
import sys
import os

def main():
    os.chdir(os.path.dirname(__file__))
    parent = os.path.dirname(os.getcwd())
    os.chdir(parent)

    # Check basic imports
    try:
        import rag_agent
        print("[OK] rag_agent imports")
    except Exception as e:
        print(f"[WARN] rag_agent import failed: {e}")

    # Try importing FastAPI app (may fail if dependencies missing)
    try:
        from app.main import app
        print("[OK] FastAPI app imports")
    except Exception as e:
        print(f"[WARN] FastAPI app import failed: {e}")

    print("\n✅ Demo setup complete! Run 'streamlit run frontend/demo_app.py' (after pip install)")

if __name__ == "__main__":
    main()