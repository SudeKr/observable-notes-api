import json, logging, os, time
from flask import Flask, request, jsonify
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

STUDENT = os.getenv("STUDENT_ID", "demo")

class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "time": self.formatTime(record),
            "level": record.levelname,
            "message": record.getMessage(),
            "student": STUDENT,
        })

handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("notes")
logger.setLevel(logging.INFO)
logger.addHandler(handler)

app = Flask(__name__)
notes = []

REQUESTS = Counter("http_requests_total", "Toplam istek", ["method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Yanit suresi", ["endpoint"])

@app.before_request
def start_timer():
    request.start_time = time.time()

@app.after_request
def record_metrics(response):
    duration = time.time() - request.start_time
    REQUESTS.labels(request.method, request.path, response.status_code).inc()
    LATENCY.labels(request.path).observe(duration)
    return response

@app.route("/health")
def health():
    return jsonify(status="ok")

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

@app.route("/notes", methods=["GET"])
def list_notes():
    logger.info("Notlar listelendi, adet=%d", len(notes))
    return jsonify(notes)

@app.route("/notes", methods=["POST"])
def add_note():
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()
    if not text:
        logger.warning("Bos not gonderildi")
        return jsonify(error="text gerekli"), 400
    notes.append({"id": len(notes) + 1, "text": text})
    logger.info("Not eklendi id=%d", len(notes))
    return jsonify(notes[-1]), 201

@app.route("/slow")
def slow():
    time.sleep(2)
    logger.info("Yavas endpoint cagirildi")
    return jsonify(status="slow done")

@app.route("/boom")
def boom():
    logger.error("Kasitli hata uretildi")
    return jsonify(error="sunucu hatasi"), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)