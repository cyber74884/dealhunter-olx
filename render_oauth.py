from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from html import escape
import os

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path != "/callback":
            body = b"OLX OAuth callback server is running."
            self.send_response(200)
        else:
            params = parse_qs(parsed.query)
            code = params.get("code", [""])[0]
            state = params.get("state", [""])[0]
            error = params.get("error", [""])[0]

            if error:
                content = "<h2>OLX отклонил авторизацию</h2>"
            elif code and state:
                content = (
                    "<h2>Код авторизации получен</h2>"
                    "<p>Скопируй значения ниже и передай их в Termux.</p>"
                    "<p><b>code:</b></p><textarea rows='5' cols='50'>"
                    + escape(code) +
                    "</textarea><p><b>state:</b></p><textarea rows='3' cols='50'>"
                    + escape(state) +
                    "</textarea>"
                )
            else:
                content = "<h2>Не получены code и state</h2>"

            body = (
                "<!doctype html><html><meta charset='utf-8'>"
                "<meta name='viewport' content='width=device-width'>"
                "<body>" + content + "</body></html>"
            ).encode("utf-8")
            self.send_response(200)

        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass

port = int(os.environ.get("PORT", "8765"))
print("OAuth callback server started")
HTTPServer(("0.0.0.0", port), Handler).serve_forever()
