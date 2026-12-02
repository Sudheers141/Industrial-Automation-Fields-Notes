from functools import partial
from argparse import ArgumentParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit


class PagesHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        file = Path(super().translate_path(path))
        if not Path(urlsplit(path).path).suffix:
            page = file.with_suffix('.html')
            if page.is_file():
                return str(page)
        return str(file)


site = Path(__file__).resolve().parent / 'dist'
handler = partial(PagesHandler, directory=str(site))
parser = ArgumentParser(description='Preview Industrial Automation Field Notes.')
parser.add_argument('--port', type=int, default=8765)
args = parser.parse_args()
with ThreadingHTTPServer(('127.0.0.1', args.port), handler) as server:
    print(f'Open http://127.0.0.1:{server.server_port} in your browser.', flush=True)
    server.serve_forever()
