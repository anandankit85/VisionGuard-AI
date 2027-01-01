"""Video inference using a pretrained Ultralytics YOLO model."""
import cv2
from ultralytics import YOLO
from .config import MODEL_NAME, CONFIDENCE

class VideoDetector:
    def __init__(self, model_name=MODEL_NAME, confidence=CONFIDENCE):
        self.model_name = model_name
        self.model = YOLO(model_name)  # downloads the small public model on first use if absent
        self.confidence = confidence

    def process(self, video_path):
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError("Could not open video. Check that it is a supported video file.")
        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        frame_index = 0
        events = []
        # Sample one frame per second to keep CPU inference manageable for a portfolio demo.
        sample_every = max(1, int(fps))
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_index % sample_every == 0:
                result = self.model.predict(frame, conf=self.confidence, verbose=False)[0]
                for box in result.boxes:
                    cls_id = int(box.cls.item())
                    label = result.names[cls_id]
                    score = float(box.conf.item())
                    if label in {"person", "car", "truck", "bus", "bicycle", "motorcycle", "dog", "cat", "backpack", "handbag", "suitcase"}:
                        seconds = frame_index / fps
                        events.append({
                            "timestamp_seconds": round(seconds, 2),
                            "label": label,
                            "confidence": round(score, 4),
                            "description": f"{label.title()} detected at {seconds:.1f} seconds in the video.",
                        })
            frame_index += 1
        cap.release()
        return events
