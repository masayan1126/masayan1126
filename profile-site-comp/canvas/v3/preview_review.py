"""Serve the adopted local site and the existing review on localhost."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit, unquote, parse_qs
HERE=Path(__file__).resolve().parent
SITE=HERE/'site'
LOCAL=HERE.parents[1]/'output/editorial-concept/site'
REVIEW=HERE.parents[1]/'output/3d-mode/review.html'
class Handler(SimpleHTTPRequestHandler):
    def translate_path(self,path):
        url=urlsplit(path)
        clean=unquote(url.path)
        if clean=='/review.html':return str(REVIEW)
        if clean in ('/compact-patterns/', '/compact-patterns/a.html', '/compact-patterns/b.html', '/compact-patterns/c.html'):
            filename = clean.rsplit('/',1)[-1] or 'review.html'
            return str(REVIEW.parents[1]/'compact-patterns'/filename)
        if clean=='/pricing-flows/':return str(REVIEW.parent/'pricing-flows.html')
        if clean=='/pricing-review/':return str(REVIEW.parent/'pricing-review.html')
        if clean=='/site-review/':return str(REVIEW.parent/'site-improvements.html')
        if clean=='/site-audit/':return str(REVIEW.parents[1]/'site-action-hierarchy/ai-audit/report.html')
        roots=(SITE,) if parse_qs(url.query).get('__source')==['public'] else (LOCAL,SITE)
        for root in roots:
            resolved=(root/clean.lstrip('/')).resolve()
            if resolved.is_relative_to(root.resolve()) and resolved.exists():
                return str(resolved)
        return str(LOCAL/'__missing__')
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Robots-Tag','noindex, nofollow')
        # The historical public form also stays local during comparison.
        self.send_header('Content-Security-Policy',"connect-src 'self'; form-action 'self'")
        super().end_headers()
    def do_POST(self):
        self.send_error(405,'Local preview does not send messages')
    def log_message(self,format,*args):pass
if __name__=='__main__':
    print('Local site ready: http://127.0.0.1:8776/ (review: /review.html)',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8776),Handler).serve_forever()
