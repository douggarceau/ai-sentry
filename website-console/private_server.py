"""Local development API. Never expose directly to the internet."""
import os, secrets, json, hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from store import connect, status
TOKEN=secrets.token_urlsafe(32)
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        if self.headers.get('Host')!='127.0.0.1:8765':
            self.send_error(403);return
        if not hmac.compare_digest(self.headers.get('Authorization','').encode(),('Bearer '+TOKEN).encode()):
            self.send_error(401);return
        if self.path!='/api/status':
            self.send_error(404);return
        try:
            with connect() as db: payload=json.dumps({'observations':status(db)}).encode()
        except Exception:
            self.send_error(503);return
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
if __name__=='__main__':
    print('Local API: http://127.0.0.1:8765/api/status')
    print('Session bearer token:',TOKEN,flush=True)
    ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
