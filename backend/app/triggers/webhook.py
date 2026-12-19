import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from app.core.executor import run_workflow
from app.saved_workflows import WORKFLOWS, WEBHOOKS


class WebhookHandler(BaseHTTPRequestHandler):

    def do_POST(self):
        parts = self.path.strip("/").split("/")

        if len(parts) != 2 or parts[0] != "hooks":
            self.reply(404, {"error": "not found"})
            return

        token = parts[1]
        if token not in WEBHOOKS:
            self.reply(404, {"error": "unknown webhook"})
            return

        length = int(self.headers.get("Content-Length", 0))
        data = {}
        if length > 0:
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw)
            except Exception:
                self.reply(400, {"error": "body is not valid JSON"})
                return

        if not isinstance(data, dict):
            self.reply(400, {"error": "JSON body must be an object"})
            return

        workflow = WORKFLOWS[WEBHOOKS[token]]
        thread = threading.Thread(target=run_workflow, args=(workflow, data))
        thread.start()

        self.reply(202, {"status": "accepted", "workflow": workflow["name"]})

    def reply(self, code, body):
        body_bytes = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body_bytes)))
        self.end_headers()
        self.wfile.write(body_bytes)


def start_webhook_server(port):
    server = HTTPServer(("127.0.0.1", port), WebhookHandler)
    print("Webhook server listening on port", port)
    server.serve_forever()
