"""F5 debug entry — import app object directly (no string import)."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

print(f"[debug_server] cwd={os.getcwd()}", flush=True)
print(f"[debug_server] app on path: {(ROOT / 'app').is_dir()}", flush=True)
print("[debug_server] importing app.main ...", flush=True)

from app.main import app  # noqa: E402

print("[debug_server] app.main imported OK", flush=True)

import uvicorn  # noqa: E402

if __name__ == "__main__":
    print("[debug_server] starting uvicorn on :8000", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=8000, loop="asyncio")
