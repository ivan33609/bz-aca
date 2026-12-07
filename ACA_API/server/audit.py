from pathlib import Path
from typing import List

LOG_PATH = Path(__file__).parent / "puf_audit.log"

from pathlib import Path
from typing import List

LOG_PATH = Path(__file__).parent / "puf_audit.log"

def tail_puf_log(n: int = 50) -> List[str]:
    if not LOG_PATH.exists():
        return []
    lines = LOG_PATH.read_text(encoding="utf-8", errors="ignore").splitlines()
    return lines[-n:][::-1]  # newest first
