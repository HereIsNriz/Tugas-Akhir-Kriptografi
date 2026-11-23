from pathlib import Path
import runpy
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "apps/medilock/backend"))
runpy.run_path(str(root / "legacy/medilock/streamlit_app.py"), run_name="__main__")
