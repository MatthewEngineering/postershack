"""Caps on image generation: the site is public, and each image is billed to one Hugging Face account."""
import json
import os
import time
from threading import Lock

from storage import DATA_DIR, write_json

PER_VISITOR_HOUR = int(os.environ.get("MAX_IMAGES_PER_VISITOR_HOUR", "5"))
PER_DAY = int(os.environ.get("MAX_IMAGES_PER_DAY", "100"))

# On disk, so a restart doesn't reset the count. [time, visitor] for each of the last 24 hours.
_USAGE = DATA_DIR / "usage.json"
_lock = Lock()


def visitor_ip(request) -> str:
    # Traefik sets X-Forwarded-For. The last entry is the one it added; a visitor can fake the rest.
    forwarded = request.headers.get("x-forwarded-for", "")
    return forwarded.split(",")[-1].strip() or request.client.host


def take(visitor: str) -> str | None:
    """Count one generation, or return why it isn't allowed."""
    now = time.time()
    with _lock:
        used = json.loads(_USAGE.read_text()) if _USAGE.exists() else []
        used = [u for u in used if u[0] > now - 86400]
        if len(used) >= PER_DAY:
            return "The site has reached its daily image limit. Please come back tomorrow."
        if sum(1 for t, v in used if v == visitor and t > now - 3600) >= PER_VISITOR_HOUR:
            return f"You can generate {PER_VISITOR_HOUR} images an hour. Please try again later."
        write_json(_USAGE, [*used, [now, visitor]])
    return None
