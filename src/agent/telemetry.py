import json
import logging
import fcntl

from pathlib import Path
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parents[2]

LOG_FILE = ROOT / "artifacts/monitoring/requests.jsonl"


def record_request(
    tool,
    status,
    duration,
    error_type=None,
    error_code=None,
    usage=None
):

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool": tool,
        "status": status,
        "duration_seconds": round(duration, 3),
        "usage": usage or {},
        "error_type": error_type,
        "error_code": error_code
    }

    try:

        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

        with open(LOG_FILE, "a", encoding="utf-8") as file:

            fcntl.flock(file, fcntl.LOCK_EX)

            file.write(
                json.dumps(event, ensure_ascii=False) + "\n"
            )

            file.flush()

    except OSError:

        logging.warning("Impossible d'ecrire le journal")