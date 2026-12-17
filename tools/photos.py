"""Takes the evidence photographs that use the puppets themselves, into studio/assets/photos.   pip install playwright    python tools/photos.py"""
import base64, functools, http.server, os, threading
from playwright.sync_api import sync_playwright
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio'); D = os.path.join(R, 'assets', 'photos'); os.makedirs(D, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=R)); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); g = b.new_page(); g.add_init_script('window.__film=1'); g.goto(f'http://127.0.0.1:{srv.server_port}/index.html'); g.wait_for_function('window.__ready||window.__err', timeout=240000); print(g.evaluate('window.__err') or 'ready')
    for n in ('yeti_far', 'yeti_glasses', 'yeti_desk', 'security'): d = base64.b64decode(g.evaluate('n=>__foiled.photo(n)', n).split(',')[1]); open(os.path.join(D, n + '.webp'), 'wb').write(d); print(n, len(d) // 1000, 'KB')
    b.close()
