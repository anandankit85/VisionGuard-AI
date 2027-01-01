from pathlib import Path
import time
from fastapi import FastAPI, UploadFile, File, HTTPException
from .config import UPLOAD_DIR
from .database import init_db, list_events, search_events
from .processor import process_video

app = FastAPI(title="VisionGuard AI", version="0.1.0", description="Video event detection and retrieval demo")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok", "service": "visionguard-api"}

@app.post("/videos/process")
async def upload_and_process(file: UploadFile = File(...)):
    allowed = {".mp4", ".avi", ".mov", ".mkv"}
    suffix = Path(file.filename or "video.mp4").suffix.lower()
    if suffix not in allowed:
        raise HTTPException(400, "Upload an MP4, AVI, MOV, or MKV video.")
    target = UPLOAD_DIR / f"{int(time.time() * 1000)}_{Path(file.filename).name}"
    content = await file.read()
    if len(content) > 200 * 1024 * 1024:
        raise HTTPException(413, "Video exceeds the 200 MB demo limit.")
    target.write_bytes(content)
    try:
        return process_video(str(target))
    except Exception as exc:
        raise HTTPException(500, f"Video processing failed: {exc}") from exc

@app.get("/events")
def events(limit: int = 200):
    return list_events(max(1, min(limit, 1000)))

@app.get("/events/search")
def event_search(q: str, limit: int = 50):
    if not q.strip():
        raise HTTPException(400, "Search query cannot be empty.")
    try:
        from .retrieval import EventRetriever
        hits = EventRetriever().query(q, limit)
        if hits:
            return {"mode": "semantic", "query": q, "results": hits}
    except Exception:
        pass
    return {"mode": "keyword_fallback", "query": q, "results": search_events(q, limit)}
