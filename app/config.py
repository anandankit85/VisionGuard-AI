from pathlib import Path
import os

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("VISIONGUARD_DATA", ROOT / "data"))
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "visionguard.db"
CHROMA_DIR = DATA_DIR / "chroma"
MODEL_NAME = os.getenv("VISIONGUARD_MODEL", "yolov8n.pt")
CONFIDENCE = float(os.getenv("VISIONGUARD_CONFIDENCE", "0.35"))
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
QUEUE_NAME = "video_jobs"
for directory in (DATA_DIR, UPLOAD_DIR, CHROMA_DIR):
    directory.mkdir(parents=True, exist_ok=True)
