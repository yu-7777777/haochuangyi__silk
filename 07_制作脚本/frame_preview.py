from http.server import BaseHTTPRequestHandler,HTTPServer
import re,pathlib
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  if not re.fullmatch('/shot[0-9]{2}b?[.](html|png)',self.path):return self.send_error(404)
  f=pathlib.Path('Silk-free')/self.path[1:]
  if f.suffix=='.html':
   data=b"""<button onclick="copyFrame()">Copy PNG</button><span></span><br><img src="%s"><script>async function copyFrame(){try{let blob=await (await fetch(document.images[0].src)).blob();await navigator.clipboard.write([new ClipboardItem({'image/png':blob})]);document.querySelector('span').textContent='Copied'}catch(e){document.querySelector('span').textContent=e.message}}</script>"""%f.with_suffix('.png').name.encode()
   data+=b"<textarea>"+__import__("base64").b64encode(f.with_suffix(".png").read_bytes())+b"</textarea>"
  else:data=f.read_bytes()
  self.send_response(200);self.send_header('Content-Type','image/png' if f.suffix=='.png' else 'text/html');self.end_headers();self.wfile.write(data)
HTTPServer(('127.0.0.1',18756),Handler).serve_forever()
