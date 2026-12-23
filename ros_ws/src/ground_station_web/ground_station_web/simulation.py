"""Optional loopback proxy for the original V14 backend; never embeds dynamics."""
import json
import math
import threading
from urllib.parse import urlparse
import urllib.request
import urllib.error


class SimulationClient:
    def __init__(self,url):
        self._force_lock = threading.RLock()
        self._force_timer = None
        self._force_owner = None
        self._baseline = None
        self._last_force = None
        self.url=url.rstrip('/')
        if self.url:
            parsed=urlparse(self.url)
            if parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost','::1') or parsed.username or parsed.password or parsed.path not in ('','/') or parsed.query or parsed.fragment:
                raise ValueError('simulation_url must be a loopback HTTP origin')
        self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def request(self,path,payload=None):
        if not self.url:raise RuntimeError('当前未启用仿真后端')
        body=json.dumps(payload,allow_nan=False).encode() if payload is not None else None
        req=urllib.request.Request(self.url+path,data=body,headers={'Content-Type':'application/json'})
        try:
            with self.opener.open(req,timeout=5) as response:return response.read(),response.headers.get_content_type()
        except urllib.error.HTTPError as exc:
            try:message=json.loads(exc.read()).get('error',str(exc))
            except (ValueError,AttributeError):message=str(exc)
            raise ValueError(message) from exc
        except OSError as exc:raise RuntimeError('V14 仿真后端未连接') from exc

    def state(self):return json.loads(self.request('/api/state')[0])

    def _schedule_restore(self):
        if self._force_timer:
            self._force_timer.cancel()
        timer = threading.Timer(2., lambda: self._expire_force(timer))
        timer.daemon = True
        self._force_timer = timer
        timer.start()

    def _expire_force(self, timer):
        with self._force_lock:
            if self._force_timer is not timer:
                return
            try:
                self._restore_force()
            except (RuntimeError, ValueError):
                self._schedule_restore()

    def _restore_force(self):
        if self._baseline is not None:
            self.request('/api/action', self._baseline)
        if self._force_timer:
            self._force_timer.cancel()
        self._force_owner = self._force_timer = self._baseline = self._last_force = None

    def _environment(self, payload):
        with self._force_lock:
            token = payload.get('stick_id')
            if not token:
                self._restore_force()
                return json.loads(self.request('/api/action', payload)[0])
            if payload.get('stick_release'):
                if token == self._force_owner:
                    self._restore_force()
                return {}
            if self._force_owner and token != self._force_owner:
                raise ValueError('另一摇杆正在施力')
            if not self._force_owner:
                env = self.state().get('environment')
                if not env:
                    raise ValueError('等待模型环境回读')
                self._baseline = dict(action='environment', current_n_mps=env['current_n_mps'],
                                      wrench_b=env['wrench_b'])
                self._force_owner = token
            # The transmitted environment is also usable by earlier station versions.
            # Apply the stick delta to the server snapshot so other axes stay intact.
            delta = payload.get('stick_force')
            if not isinstance(delta, list) or len(delta) != 3 or not all(
                    isinstance(v, (float, int)) and math.isfinite(v) and abs(v) <= 500 for v in delta):
                self._restore_force()
                raise ValueError('扰动力需要三个有限的牛顿分量')
            wrench = list(self._baseline['wrench_b'])
            for axis, value in enumerate(delta):
                wrench[axis] = min(500., max(-500., wrench[axis] + value))
            self._schedule_restore()
            if wrench != self._last_force:
                self.request('/api/action', dict(self._baseline, wrench_b=wrench))
                self._last_force = wrench
            return {}

    def action(self,payload):
        allowed={'environment','run','pause','step','reset','initial','command','owner','save_session','load_session','export_csv','prop_pair_lower_on','prop_pair_lower_off','disturbance_on','disturbance_off','slosh_on','slosh_off','slosh_preview','slosh_kick','slosh_return'}
        if payload.get('action') not in allowed:raise ValueError('不支持的仿真操作')
        if payload.get('action')=='step' and payload.get('count',1)!=1:raise ValueError('网页单步每次推进一个采样')
        if 'dt' in payload:
            value=float(payload['dt'])
            if not math.isfinite(value) or not .001<=value<=.1:raise ValueError('采样周期必须为0.001至0.1秒')
        if payload.get('action')=='environment':
            current=payload.get('current_n_mps',[]);wrench=payload.get('wrench_b',[])
            if (len(current)!=3 or len(wrench)!=6 or
                    not all(isinstance(v,(int,float)) and math.isfinite(v) for v in current+wrench) or
                    math.hypot(*current)>3 or any(abs(v)>limit for v,limit in zip(wrench,[500]*3+[100]*3))):
                raise ValueError('海流应为3轴有限值且合速≤3m/s；载荷为6轴有限值，力≤500N、矩≤100Nm')
            return self._environment(payload)
        if payload.get('action')=='initial':
            values=payload.get('state',[])
            if len(values) not in (12,13,14) or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in values):raise ValueError('初始状态必须为12至14个有限数值')
        with self._force_lock:
            if self._force_owner and payload.get('action') in (
                    'initial', 'reset', 'save_session', 'load_session', 'slosh_return', 'slosh_preview'):
                self._restore_force()
            return json.loads(self.request('/api/action',payload)[0])
