from flask import Flask, jsonify
import redis
import os

app = Flask(__name__)

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=6379,
    decode_responses=True
)


@app.route("/")
def home():
    return jsonify({
        "message": "Hello from Flask on Docker Swarm!"
    })


@app.route("/api")
def api():
    count = redis_client.incr("request_count")

    return jsonify({
        "application": "Flask",
        "message": "Hello from the Flask backend!",
        "request_count": count
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
