import json
import pika
from .config import RABBITMQ_URL, QUEUE_NAME

def enqueue_video(path):
    connection = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.basic_publish(exchange="", routing_key=QUEUE_NAME, body=json.dumps({"video_path": str(path)}),
                          properties=pika.BasicProperties(delivery_mode=2))
    connection.close()
