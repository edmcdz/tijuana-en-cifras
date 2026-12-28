#!/usr/bin/env python3
"""Sirve public/ en http://localhost:8000 con direcciones sin .html, igual que Cloudflare Pages. Otro puerto: servidor.py 9000"""
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit
PUB = Path(__file__).resolve().parent.parent/'public'

class Paginas(SimpleHTTPRequestHandler):
    def __init__(self, *a): super().__init__(*a, directory=str(PUB))
    def send_head(self):
        ruta = unquote(urlsplit(self.path).path)
        # /datos es una página y también una carpeta: gana la página
        if ruta != '/' and not ruta.endswith('/') and Path(self.translate_path(ruta + '.html')).is_file(): self.path = ruta + '.html'
        return super().send_head()
    def send_error(self, code, message=None, explain=None):
        if code != 404: return super().send_error(code, message, explain)
        h = (PUB/'404.html').read_bytes()
        self.send_response(404); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(h))); self.end_headers()
        if self.command != 'HEAD': self.wfile.write(h)

if __name__ == '__main__':
    puerto = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f'http://localhost:{puerto}')
    try: ThreadingHTTPServer(('127.0.0.1', puerto), Paginas).serve_forever()
    except KeyboardInterrupt: pass
