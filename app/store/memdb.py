from typing import Dict, Any, List
from datetime import datetime

# Simple in-memory store so UI never breaks
PAPER_POSITIONS: List[Dict[str, Any]] = []
PAPER_ORDERS: List[Dict[str, Any]] = []

def now_iso():
    return datetime.utcnow().isoformat() + "Z"
