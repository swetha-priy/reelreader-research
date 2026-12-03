"""Serve the analyzer locally with the trained Keras classifier."""
import json
from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path
from sentiment import MODEL

ROOT = Path(__file__).resolve().parent
if not MODEL.is_file():
    raise SystemExit("Run python sentiment.py train first.")
import tensorflow as tf
model = tf.keras.models.load_model(MODEL, compile=False)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "web"), **kwargs)

    def respond(self, data):
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/status":
            self.respond({"model": True})
        else:
            super().do_GET()

    def do_POST(self):
        if self.path != "/api/predict":
            return self.send_error(404)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 65000:
                raise ValueError()
            text = json.loads(self.rfile.read(length))["text"]
            if not isinstance(text, str) or not text.strip() or len(text) > 5000:
                raise ValueError()
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        value = model(tf.constant([text.replace("<br />", " ")]), training=False)
        self.respond({"score": float(value[0, 0])})


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000 in your browser.", flush=True)
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
