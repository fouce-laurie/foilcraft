"""Repeated ROS shutdown signals must not abandon an Octave worker."""
import ast
import os
from pathlib import Path
import signal
import subprocess
from types import SimpleNamespace


def test_repeated_interrupt_during_worker_reaping_is_completed():
    path=Path(__file__).resolve().parents[1]/'native/auv_model_v14/stonefish_v14/server.py'
    tree=ast.parse(path.read_text())
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Model')
    close=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='close')
    main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    shutdown=next(n for n in ast.walk(main) if isinstance(n,ast.Try) and n.finalbody)
    cleanup=ast.FunctionDef(name='cleanup',args=ast.arguments(posonlyargs=[],args=[],kwonlyargs=[],kw_defaults=[],defaults=[]),body=shutdown.finalbody,decorator_list=[])
    events=[]
    class Worker:
        def poll(self):return None
        def terminate(self):events.append('terminate')
        def kill(self):events.append('kill')
        def wait(self,timeout):
            events.append('wait')
            if events.count('wait')==1:
                os.kill(os.getpid(),signal.SIGINT)
                raise subprocess.TimeoutExpired('native worker',timeout)
            events.append('reaped')
    model=SimpleNamespace(closed=False,bridge=None,running=True,viewer=None,process=Worker(),reset_pacing=lambda:None)
    scope=dict(subprocess=subprocess,signal=signal,server=SimpleNamespace(server_close=lambda:None),model=model)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[close,cleanup],type_ignores=[])),str(path),'exec'),scope)
    model.close=lambda:scope['close'](model)
    old_int=signal.getsignal(signal.SIGINT);old_term=signal.getsignal(signal.SIGTERM)
    try:
        scope['cleanup']()
    finally:
        signal.signal(signal.SIGINT,old_int);signal.signal(signal.SIGTERM,old_term)
    assert events==['terminate','wait','kill','wait','reaped']
    model.close()
    assert events.count('terminate')==1
