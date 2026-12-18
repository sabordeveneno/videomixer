#!/usr/bin/env python3
"""Serve esta pasta e aceita gravar mixer-data.json (presets/configurações sincronizados).
Uso:  python3 server.py [porta]        (padrão 8000)
Senha opcional:  MIXER_TOKEN=segredo python3 server.py
Abra no celular o endereço da rede mostrado abaixo (a câmera do navegador exige https fora do localhost)."""
import http.server,json,os,socket,sys,tempfile
ROOT=os.path.dirname(os.path.abspath(__file__));DATA='mixer-data.json';TOKEN=os.environ.get('MIXER_TOKEN','');MAX=8*1024*1024
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=ROOT,**k)
    def end_headers(s):s.send_header('Cache-Control','no-store');super().end_headers()
    def _auth(s):return not TOKEN or s.headers.get('Authorization')=='Bearer '+TOKEN
    def do_GET(s):
        if s.path.split('?')[0]=='/'+DATA and not s._auth():return s.send_error(401)
        super().do_GET()
    def do_PUT(s):
        if s.path.split('?')[0]!='/'+DATA:return s.send_error(403)
        if not s._auth():return s.send_error(401)
        n=int(s.headers.get('Content-Length',0))
        if n<=0 or n>MAX:return s.send_error(413)
        try:
            j=json.loads(s.rfile.read(n));assert j.get('app')=='mixer-video' and j.get('kind')=='all'
        except Exception:return s.send_error(400)
        fd,tmp=tempfile.mkstemp(dir=ROOT);os.write(fd,json.dumps(j,ensure_ascii=False).encode());os.close(fd)
        os.replace(tmp,os.path.join(ROOT,DATA));s.send_response(204);s.end_headers()
port=int(sys.argv[1]) if len(sys.argv)>1 else 8000
try:ip=[l for l in [socket.gethostbyname(socket.gethostname())] if l][0]
except Exception:ip='IP-do-PC'
print(f'Mixer: http://localhost:{port}/mixer.html   |   na rede: http://{ip}:{port}/mixer.html')
http.server.ThreadingHTTPServer(('0.0.0.0',port),H).serve_forever()
