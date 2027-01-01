"""RabbitMQ worker. Run after starting RabbitMQ: python worker.py"""
import json
import pika
from app.config import RABBITMQ_URL, QUEUE_NAME
from app.database import init_db
from app.processor import process_video

init_db()
connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
channel = connection.channel()
channel.queue_declare(queue=QUEUE_NAME, durable=True)
channel.basic_qos(prefetch_count=1)

def handle(ch, method, properties, body):
    job = json.loads(body)
    try:
        result = process_video(job["video_path"])
        print(f"Completed {job['video_path']}: {result['events_detected']} events")
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as exc:
        print(f"Job failed: {exc}")
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

channel.basic_consume(queue=QUEUE_NAME, on_message_callback=handle)
print("VisionGuard worker waiting for video jobs...")
channel.start_consuming()
