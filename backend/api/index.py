"""Vercel serverless ASGI entrypoint."""
import sys
from pathlib import Path

current_dir = Path(__file__).resolve().parent  # /backend/api
backend_dir = current_dir.parent               # /backend
project_root = backend_dir.parent              # /ol-poddo

for candidate in (project_root, backend_dir, current_dir):
    candidate_str = str(candidate)
    if candidate_str not in sys.path:
        sys.path.insert(0, candidate_str)

from backend.main import app  # noqa: E402

__all__ = ["app"]
