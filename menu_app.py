"""Small, dependency-free menu web application."""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

MENU = [
    {"id": 1, "name": "Nasi Lemak", "price_rm": 8.50, "description": "Coconut rice, sambal and the essentials.", "mark": "01"},
    {"id": 2, "name": "Mee Goreng", "price_rm": 7.00, "description": "A warm plate with a little kick.", "mark": "02"},
    {"id": 3, "name": "Teh Tarik", "price_rm": 3.00, "description": "Pulled tea, made for the afternoon.", "mark": "03"},
]


def menu_total(item_ids):
    """Return total in integer sen; reject unknown item IDs."""
    prices = {item["id"]: round(item["price_rm"] * 100) for item in MENU}
    if not isinstance(item_ids, list) or not item_ids or any(type(x) is not int or x not in prices for x in item_ids):
        raise ValueError("items must be a nonempty list of valid integer IDs")
    return sum(prices[x] for x in item_ids)


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        route = urlparse(self.path).path
        if route == "/health":
            self.send_json(200, {"app": "itnb4624-menu", "status": "ok"})
        elif route == "/api/menu":
            self.send_json(200, {"items": MENU})
        elif route == "/":
            body = (Path(__file__).resolve().parent / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if urlparse(self.path).path != "/api/orders":
            return self.send_json(404, {"error": "not found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 1 or size > 4096:
                raise ValueError("request body must be 1–4096 bytes")
            data = json.loads(self.rfile.read(size))
            total = menu_total(data["items"])
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            return self.send_json(400, {"error": str(exc)})
        self.send_json(200, {"total_rm": f"{total / 100:.2f}"})


def main():
    config = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    server = ThreadingHTTPServer((config["host"], config["port"]), Handler)
    print(f"Serving on http://{config['host']}:{config['port']}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
