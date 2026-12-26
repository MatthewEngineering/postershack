"""Generated images on local disk: DATA_DIR/images/<uuid>.png, listed in DATA_DIR/metadata.json."""
import json
import os
import re
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import RLock

DATA_DIR = Path(os.environ.get("DATA_DIR", "data")).resolve()
IMAGES_DIR = DATA_DIR / "images"
METADATA = DATA_DIR / "metadata.json"
# Images older than this are deleted when a new one is saved.
KEEP_DAYS = int(os.environ.get("KEEP_DAYS", "90"))

IMAGES_DIR.mkdir(parents=True, exist_ok=True)
_lock = RLock()
_NAME = re.compile(r"[0-9a-f-]{36}\.png")


def write_json(path: Path, value) -> None:
    """Replace the file in one step, so a crash can't leave half of it."""
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value))
    tmp.replace(path)


def image_path(name: str) -> Path:
    if not _NAME.fullmatch(name):
        raise ValueError("not an image name")
    return IMAGES_DIR / name


def load() -> list:
    """Every image's {file, prompt, ts}, newest first."""
    with _lock:
        return json.loads(METADATA.read_text()) if METADATA.exists() else []


def save(image, prompt: str) -> None:
    name = f"{uuid.uuid4()}.png"
    now = datetime.now(timezone.utc)
    image.save(image_path(name), format="PNG")
    with _lock:
        cutoff = now - timedelta(days=KEEP_DAYS)
        keep = []
        for r in load():
            if datetime.fromisoformat(r["ts"]) >= cutoff:
                keep.append(r)
            else:
                image_path(r["file"]).unlink(missing_ok=True)
        write_json(METADATA, [{"file": name, "prompt": prompt, "ts": now.isoformat()}, *keep])


def delete(name: str) -> None:
    with _lock:
        write_json(METADATA, [r for r in load() if r["file"] != name])
        image_path(name).unlink(missing_ok=True)
