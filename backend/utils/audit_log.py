import structlog
import json
from datetime import datetime

logger = structlog.get_logger()

def log_event(event_type: str, data: dict):
    """Write immutable audit log entry"""
    entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "event": event_type,
        "data": data
    }
    # In prod: write to secure, append-only log store
    with open("logs/audit.log", "a") as f:
        f.write(json.dumps(entry) + "\n")
    logger.info(event_type, **data)
