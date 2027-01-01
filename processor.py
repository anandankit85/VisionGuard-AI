from pathlib import Path
from .database import insert_event
from .detector import VideoDetector

_detector = None

def process_video(video_path: str):
    global _detector
    if _detector is None:
        _detector = VideoDetector()
    path = Path(video_path)
    events = _detector.process(path)
    saved = []
    for event in events:
        event_id = insert_event(path.name, event["timestamp_seconds"], event["label"], event["confidence"],
                                event["description"], _detector.model_name)
        saved_event = {"id": event_id, "video_name": path.name, **event, "model_version": _detector.model_name}
        try:
            from .retrieval import EventRetriever
            EventRetriever().add(event_id, event["description"], {"label": event["label"], "video_name": path.name,
                                                                    "timestamp_seconds": event["timestamp_seconds"]})
        except Exception as exc:
            # Detection and persistence remain usable if optional semantic search is unavailable.
            print(f"Semantic index skipped: {exc}")
        saved.append(saved_event)
    return {"video_name": path.name, "events_detected": len(saved), "events": saved}
