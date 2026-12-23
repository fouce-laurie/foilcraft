#!/usr/bin/env python3
"""Launch one V14 service per port, reusing only this deployment's instance."""
from pathlib import Path
import argparse, fcntl, json, os, signal, socket, subprocess, sys, time, urllib.error, urllib.request
DEPLOY=Path(__file__).resolve().parents[1]/'native/auv_model_v14/stonefish_v14'
p=argparse.ArgumentParser()
p.add_argument('--port',type=int,default=8140)
p.add_argument('--no-viewer',action='store_true')
p.add_argument('--no-browser',action='store_true')
args=p.parse_args()
if not 1<=args.port<=65535:p.error('port must be between 1 and 65535')
url=f'http://127.0.0.1:{args.port}'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def existing():
    try:
        with opener.open(url+'/api/identity',timeout=2) as response:identity=json.load(response)
    except (OSError,ValueError,urllib.error.URLError):return False
    if identity.get('deployment')!=str(DEPLOY):return False
    if identity.get('model_version',14)!=int(os.environ.get('FOIL_MODEL_VERSION','15')):
        sys.exit('该端口上的仿真实例使用另一版水动力模型。请另选端口或关闭现有实例。')
    if os.environ.get('V14_ROS_BRIDGE')=='1' and not identity.get('ros_enabled'):
        sys.exit('当前端口上是独立仿真，请先退出该实例后启动 ROS 连接模式；原状态不会被覆盖。')
    for action in (() if args.no_viewer else ('viewer','focus')):
        request=urllib.request.Request(url+'/api/action',data=json.dumps({'action':action}).encode(),headers={'Content-Type':'application/json'})
        try:
            with opener.open(request,timeout=5) as response:response.read()
        except urllib.error.HTTPError as error:
            # Setting viewer_enabled precedes readiness validation in the source
            # server, so it will open the viewer when model loading completes.
            if error.code!=400 or '模型仍在加载' not in error.read().decode():raise
    print(f"复用已运行的 V{identity.get('model_version',14)} 仿真：{url}（状态与历史保留）",flush=True)
    return True
if existing():sys.exit(0)
lock=(DEPLOY/'results'/f'launcher-{args.port}.lock').open('a')
try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:
    for _ in range(40):
        if existing():sys.exit(0)
        time.sleep(.1)
    sys.exit(f'V14 正在启动或端口不可用：{url}；请查看 results/worker.log。')
if existing():sys.exit(0)
try:
    with socket.create_connection(('127.0.0.1',args.port),timeout=1):pass
except OSError:pass
else:sys.exit(f'端口 {args.port} 已被其他服务占用；请使用 --port 8141。未终止任何程序。')
command=[sys.executable,str(DEPLOY/'server.py'),*sys.argv[1:]]
child=subprocess.Popen(command,cwd=DEPLOY.parent,start_new_session=True)
def forward(signum,_):
    if child.poll() is None:child.send_signal(signum)
for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,forward)
code=child.wait()
if code in (-signal.SIGINT,-signal.SIGTERM):sys.exit(0)
if code:
    print(f'V14 后端异常退出（代码 {code}）；请查看 results/worker.log。端口 {args.port} 上的其他程序未被终止。',file=sys.stderr)
sys.exit(code)
