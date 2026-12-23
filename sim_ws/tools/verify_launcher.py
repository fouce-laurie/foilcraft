from pathlib import Path
import json,subprocess,threading,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
BASE=Path(__file__).resolve().parents[1];root=BASE.parent
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def identity():
 with opener.open('http://127.0.0.1:8140/api/identity',timeout=2) as response:return json.load(response)
before=identity()
for _ in range(2):
 r=subprocess.run(['bash',str(BASE/'tools/run_native.sh'),'--no-viewer'],cwd=root,capture_output=True,text=True,timeout=10)
 assert r.returncode==0 and '复用' in r.stdout,(r.returncode,r.stdout,r.stderr)
after=identity();assert after['pid']==before['pid']
class Foreign(BaseHTTPRequestHandler):
 def do_GET(self):self.send_response(404);self.end_headers()
 def log_message(self,*_):pass
server=ThreadingHTTPServer(('127.0.0.1',0),Foreign);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
try:
 r=subprocess.run(['bash',str(BASE/'tools/run_native.sh'),'--no-viewer','--port',str(server.server_port)],cwd=root,capture_output=True,text=True,timeout=10)
 assert r.returncode!=0 and '被其他服务占用' in r.stderr and 'Traceback' not in r.stderr,r.stderr
 with opener.open('http://127.0.0.1:8140/api/identity',timeout=2) as response:assert json.load(response)['pid']==before['pid']
finally:server.shutdown();server.server_close()
report={'passed':True,'duplicate_launch_reuses_pid':after['pid'],'foreign_port_rejected_cleanly':True,'existing_service_preserved':True}
(BASE/'verification/20261115_realtime/launcher_validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
