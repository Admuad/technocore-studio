#!/usr/bin/env python3
import http.server
import urllib.error
import urllib.parse
import urllib.request
import os

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

ALLOWED_PREFIXES = (
    'https://technocore.chat/',
    'http://technocore.chat/',
    'https://faucet.flop.network/',
    'https://testnet.flop.network/',
    'https://gateway.testnet.flop.network/',
    'https://api.flop.network/',
)


class StudioHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def _send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')

    def _handle_proxy(self, method='GET'):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        target_url = params.get('url', [None])[0]

        if not target_url or not target_url.startswith(ALLOWED_PREFIXES):
            self.send_response(400)
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(b'Invalid target URL')
            return

        body = None
        headers = {
            'User-Agent': 'Mozilla/5.0 (compatible; TechnocoreStudio/1.2)',
            'Accept': 'application/json, text/plain, */*',
            'Connection': 'close',
        }
        if method == 'POST':
            length = int(self.headers.get('Content-Length', 0) or 0)
            body = self.rfile.read(length) if length > 0 else b'{}'
            headers['Content-Type'] = self.headers.get('Content-Type', 'application/json')

        try:
            req = urllib.request.Request(target_url, data=body, method=method, headers=headers)
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = resp.read()
                status = resp.status
                content_type = resp.headers.get('Content-Type', 'text/plain; charset=utf-8')
                self.send_response(status)
                self.send_header('Content-Type', content_type)
                self._send_cors_headers()
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            content_type = e.headers.get('Content-Type', 'application/json; charset=utf-8') if e.headers else 'text/plain'
            self.send_response(e.code)
            self.send_header('Content-Type', content_type)
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(data)
        except Exception as e:
            self.send_response(502)
            self.send_header('Content-Type', 'text/plain')
            self._send_cors_headers()
            self.end_headers()
            self.wfile.write(f'Proxy Error: {e}'.encode('utf-8'))

    def do_GET(self):
        if self.path.startswith('/api/proxy?'):
            self._handle_proxy('GET')
            return
        super().do_GET()

    def do_POST(self):
        if self.path.startswith('/api/proxy?'):
            self._handle_proxy('POST')
            return
        self.send_response(405)
        self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()


if __name__ == '__main__':
    server_address = ('', PORT)
    httpd = http.server.ThreadingHTTPServer(server_address, StudioHandler)
    print(f'Technocore Studio server running on http://localhost:{PORT}')
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
