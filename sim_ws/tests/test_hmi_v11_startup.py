"""V1.1 startup checks without a network listener or a second ROS deployment."""
import errno
import io
from pathlib import Path
import socket
import sys
import urllib.error
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
pytest.importorskip('PySide6')
import run_hmi_v11_route as runner


def test_model_readiness(monkeypatch):
    snapshots = iter([{'status': '正在加载'}, {'state': [0]}, {'state': [0], 'capacity': 0.01},
                      {'error': 'worker exited'}])
    monkeypatch.setattr(runner, 'request', lambda port, path: next(snapshots))
    assert not runner.model_ready(18140)
    assert not runner.model_ready(18140)
    assert runner.model_ready(18140)
    with pytest.raises(RuntimeError, match='worker exited'):
        runner.model_ready(18140)


def test_backend_error_detail(monkeypatch):
    def reject(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 400, 'Bad Request', {},
                                     io.BytesIO('{"error":"模型仍在加载"}'.encode()))
    monkeypatch.setattr(runner.HTTP, 'open', reject)
    with pytest.raises(RuntimeError, match='POST .*18140/api/action HTTP 400.*模型仍在加载'):
        runner.request(18140, 'action', {'action':'run'})


def test_reuse_but_reject_listener(monkeypatch):
    factory = MagicMock()
    sock = factory.return_value.__enter__.return_value
    monkeypatch.setattr(socket, 'socket', factory)
    runner.check_port(19114)
    sock.setsockopt.assert_called_once_with(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind.assert_called_once_with(('127.0.0.1', 19114))
    sock.listen.side_effect = OSError(errno.EADDRINUSE, 'busy')
    with pytest.raises(RuntimeError, match='19114 已占用'):
        runner.check_port(19114)


def test_native_power_request_guards():
    import json
    from types import SimpleNamespace
    pytest.importorskip('rclpy')
    from v14_native_bridge.runtime import NativeBridge, CommandBank
    bank = CommandBank()
    node = SimpleNamespace(bank=bank, sim_time=lambda: 10.)
    def send(owner, stamp, on):
        bank.owner = owner
        body = dict(index=0, on=on, token='req')
        NativeBridge.on_power(node, SimpleNamespace(data=json.dumps(dict(stamp_sec=stamp, body=body))))
    for args in [('manual',10,False),('ros',8,False),('ros',11,False),('ros',10,0)]:
        send(*args)
        assert all(bank.power) and not bank.power_token
    send('ros',10,False)
    assert bank.status()['power_state'] == [False]+[True]*7
    assert bank.status()['power_token'] == 'req'


@pytest.mark.parametrize('occupied', [18140, 18765, 19114])
def test_fresh_fallback_and_exclusion(occupied, tmp_path, monkeypatch):
    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    (tmp_path/'sim_ws/native/auv_model_v14/stonefish_v14/results').mkdir(parents=True)
    # 使用系统分配的本地端口，不和开发机正在使用的三屏端口竞争。
    check = runner.check_port
    with socket.socket() as existing:
        existing.bind(('127.0.0.1', 0))
        busy = existing.getsockname()[1]
        monkeypatch.setattr(runner, 'check_port', lambda port: check(busy if port == occupied else 0))
        existing.listen(1)
        first, guard = runner.select_instance(False)
        with guard:
            assert first == (18201, 18801, 19201, 201)
            second, other = runner.select_instance(False)
            with other:
                assert second == (18202, 18802, 19202, 202)
            assert existing.getsockopt(socket.SOL_SOCKET, socket.SO_ACCEPTCONN)
    monkeypatch.setattr(runner, 'check_port', lambda port: check(0))
    preferred, released = runner.select_instance(False)
    with released:
        assert preferred == (18140, 18765, 19114, 217)


def test_fresh_avoids_foreign_launcher_lock(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, 'ROOT', tmp_path)
    monkeypatch.setattr(runner, 'check_port', lambda port: None)
    results = tmp_path/'sim_ws/native/auv_model_v14/stonefish_v14/results'
    results.mkdir(parents=True)
    with (results/'launcher-18140.lock').open('a') as lock:
        runner.fcntl.flock(lock, runner.fcntl.LOCK_EX)
        selection, guard = runner.select_instance(False)
        with guard:
            assert selection[0] == 18201
