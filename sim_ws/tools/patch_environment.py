#!/usr/bin/env python3
"""Install environment-only RPC using the original V14 parameter ports."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'native/auv_model_v14/stonefish_v14'
p=root/'server.py';s=p.read_text()
if "if action=='environment':" not in s:
    anchor="        if action=='advance':raise ValueError('advance仅用于内部ROS适配器')"
    assert anchor in s
    s=s.replace(anchor,anchor+"""
        if action=='environment':
            current=np.asarray(body.get('current_n_mps'),dtype=float)
            wrench=np.asarray(body.get('wrench_b'),dtype=float)
            if (current.shape!=(3,) or wrench.shape!=(6,) or
                    not np.isfinite(np.r_[current,wrench]).all() or
                    np.linalg.norm(current)>3. or np.any(np.abs(wrench)>[500,500,500,100,100,100])):
                raise ValueError('环境输入需要有限 NED 海流三轴（合速≤3m/s）和 FRD 六轴载荷（力≤500N，矩≤100Nm）')
            with self.lock:
                if self.parameters is None:raise ValueError('模型仍在加载')
                self.requests.put(dict(action=action,current_n_mps=current.tolist(),wrench_b=wrench.tolist()))
                self.pace_wake.set()
            return {'notice':'环境输入已排队；保持当前时间、状态和 ROS 控制权'}
""")
    s=s.replace("'dashboard','native_rhs'","'dashboard','environment','native_rhs'")
    p.write_text(s)
p=root/'matlab/v14_worker.m';s=p.read_text()
if "case 'environment'" not in s:
    anchor="   case 'parameters'"
    assert anchor in s
    s=s.replace(anchor,"""   case 'environment'
    validateattributes(request.current_n_mps,{'numeric'},{'real','finite','numel',3});
    validateattributes(request.wrench_b,{'numeric'},{'real','finite','numel',6});
    assert(norm(request.current_n_mps)<=3 && all(abs(request.wrench_b(:))<=[500;500;500;100;100;100]));
    P.env.current_n=request.current_n_mps(:);P.test.external_wrench_b=request.wrench_b(:);
    [~,d]=v14_disturbance_diagnostics(state,command,P,time,disturbance);
"""+anchor)
    s=s.replace("  packet.dashboard=v14_dashboard", "  packet.environment=struct('current_n_mps',P.env.current_n,'wrench_b',P.test.external_wrench_b,'frame','FRD_about_O');\n  packet.dashboard=v14_dashboard")
    s=s.replace("{'ready','parameters','snapshot','restore'", "{'ready','environment','parameters','snapshot','restore'")
    p.write_text(s)
