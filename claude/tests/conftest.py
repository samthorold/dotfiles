import sys
from pathlib import Path

CLAUDE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CLAUDE / "hooks"))
sys.path.insert(0, str(CLAUDE / "bin"))
