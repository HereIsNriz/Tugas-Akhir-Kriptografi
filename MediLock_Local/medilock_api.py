from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root / "apps/medilock/backend"), str(root)]
from apps.medilock.backend.medilock_api import app
