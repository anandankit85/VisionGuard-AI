# VisionGuard AI — Smart Home Video Event Detection & Retrieval

A portfolio project designed around the advertised InstaVision Junior Applied AI Engineer skill areas. It analyses sample video, detects selected objects, stores timestamped event descriptions, exposes REST APIs, supports semantic retrieval with ChromaDB, and provides a monitoring dashboard.

> **Honest scope:** this repository is a local-first learning/MVP implementation. It uses a pretrained YOLOv8n model for inference; it does not claim custom model training, segmentation, production-grade RAG, AWS deployment, ArgoCD, or a production monitoring service. Those are documented extension tasks. Use only synthetic, public-domain, or appropriately licensed footage. Do not upload private household footage without informed consent.

## Architecture

```text
Sample video
    |
    v
FastAPI upload endpoint ---> OpenCV frame sampling ---> YOLOv8 object detection
                                                        |
                                                        v
                                         Timestamped event descriptions
                                             |                 |
                                             v                 v
                                          SQLite       ChromaDB embeddings
                                             |                 |
                                             +-------> Search API
                                                        |
                                                        v
                                               Streamlit dashboard

Optional asynchronous path: RabbitMQ queue + worker (worker.py)
```

## What it demonstrates

- Python API development with FastAPI and input validation.
- Video decoding and frame sampling with OpenCV.
- Object detection inference using PyTorch-backed Ultralytics YOLO.
- Event persistence and metadata with SQLite.
- Semantic retrieval using ChromaDB and sentence-transformers, with keyword fallback.
- Basic detection-count and category monitoring in Streamlit.
- Automated tests and an optional RabbitMQ worker architecture.

## Quick start (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The first inference may download `yolov8n.pt` automatically. Keep the API running, open another terminal in the same virtual environment, and run:

```powershell
streamlit run dashboard.py
```

Open the dashboard URL shown by Streamlit (normally http://localhost:8501). FastAPI docs are at http://localhost:8000/docs.

## API

- `GET /health` — service health.
- `POST /videos/process` — upload and process an MP4/AVI/MOV/MKV (maximum 200 MB).
- `GET /events?limit=200` — latest stored events.
- `GET /events/search?q=person near entrance` — semantic search when ChromaDB is available; otherwise keyword fallback.

Example upload with curl:

```bash
curl -X POST "http://localhost:8000/videos/process" -F "file=@sample.mp4"
```

## Optional RabbitMQ worker

Start the broker:

```bash
docker compose up -d rabbitmq
```

In a separate terminal:

```bash
python worker.py
```

The worker consumes jobs from the durable `video_jobs` queue. To enqueue a file programmatically:

```python
from app.queueing import enqueue_video
enqueue_video("data/uploads/sample.mp4")
```

The current upload endpoint processes synchronously for a simple local demo; wire `enqueue_video()` into a separate queued-upload endpoint if you want all uploads to use the worker path.

## Tests

```bash
pytest -q
```

## Evaluation plan (report real results, do not invent metrics)

Create a small evaluation set with consented or openly licensed clips and manually label frames. Record:

- Per-class precision, recall and F1 using matched predicted/ground-truth boxes at a declared IoU threshold.
- Detection mAP if you create a properly formatted labelled dataset.
- False positives and false negatives by class and lighting condition.
- Mean and p95 inference latency per sampled frame and per video.
- Number of sampled frames, video duration, hardware, model version and confidence threshold.

Do not report model quality from detection counts alone. Add a `results/` folder with the dataset card, evaluation script, and measured results after running experiments.

## Important limitations

- YOLOv8n COCO weights recognise common classes, not a dedicated package-delivery class. Package detection needs a suitable labelled dataset/model.
- This starter does not implement pixel-level segmentation or custom training/fine-tuning.
- Semantic search retrieves event descriptions; there is no generative LLM answer layer yet. Add a grounded RAG answer step only after retrieval quality is evaluated.
- ChromaDB and embedding dependencies are optional at runtime; API falls back to keyword search if they cannot initialise.
- SQLite is suitable for local development, not a high-concurrency production deployment.
- No AWS, ArgoCD, Prometheus/Grafana, or production security controls are configured.

## Suggested next milestones

1. Build a labelled evaluation dataset and measure precision/recall/F1/mAP.
2. Add a segmentation model and compare it with detection-only results.
3. Add a grounded LLM answer layer that cites retrieved event IDs/timestamps; evaluate faithfulness and retrieval relevance with human-labelled questions.
4. Add LLM-as-judge only as a secondary metric and compare it with human review.
5. Move long-running jobs fully behind RabbitMQ and expose job status APIs.
6. Add structured logs, Prometheus metrics, Grafana dashboards and alert thresholds.
7. Containerise the API/worker and document an AWS deployment; add ArgoCD only after Kubernetes manifests exist.

## Repository structure

```text
visionguard-ai/
├── app/                 # API, detector, persistence, retrieval and queue helpers
├── tests/               # automated tests
├── data/                # local videos, SQLite and vector index (ignored by Git)
├── dashboard.py         # Streamlit dashboard
├── worker.py            # optional RabbitMQ consumer
├── docker-compose.yml   # RabbitMQ for local asynchronous processing
├── requirements.txt
└── README.md
```
