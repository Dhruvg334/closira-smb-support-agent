from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
LOGS_DIR = ROOT_DIR / "logs"

SOP_PATH = DATA_DIR / "bloom_aesthetics_sop.json"
ESCALATION_LOG_PATH = LOGS_DIR / "escalations.jsonl"