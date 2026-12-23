"""Run the simulated boat as a TCP peer for main.py --tcp (no Qt event loop needed)."""

import argparse
import logging
from select import select
from socketserver import BaseRequestHandler, TCPServer
from time import monotonic

from hmi.protocol.parameters import Profile
from .wire_boat import PERIOD_MS, WireBoat, demo_profile


class BoatConnection(BaseRequestHandler):
    def handle(self):
        boat = self.server.boat
        boat.reset_link()
        sock = self.request
        sock.settimeout(2)
        next_sample = monotonic()
        try:
            while True:
                now = monotonic()
                if now >= next_sample:
                    sock.sendall(b''.join(boat.frames()))
                    next_sample = now + PERIOD_MS / 1000
                readable, _, _ = select([sock], [], [], max(0, next_sample - monotonic()))
                if readable:
                    data = sock.recv(4096)
                    if not data:
                        return
                    for reason in boat.receive(data):
                        logging.warning('模拟艇拒收遥控 %s', reason)
        except (ConnectionError, TimeoutError):
            return


class BoatServer(TCPServer):
    """One desktop connection at a time. A reconnect preserves the boat's settings."""
    def __init__(self, address, profile=None):
        self.boat = WireBoat(profile)
        super().__init__(address, BoatConnection)


def main():
    parser = argparse.ArgumentParser(description='V1.1 模拟艇 TCP 服务')
    parser.add_argument('--host', default='127.0.0.1', help='监听地址')
    parser.add_argument('--port', type=int, default=9000, help='监听端口')
    parser.add_argument('--profile', metavar='JSON', help='默认直读十进制，可指定与上位机相同的定标文件或 bench')
    parser.add_argument('--web', action='store_true', help='用模拟艇网页设置各帧参数和发送周期')
    parser.add_argument('--no-browser', action='store_true', help='只在终端打印模拟艇网址')
    args = parser.parse_args()
    try:
        if args.profile in (None, 'raw'):
            profile = Profile(direct_counts=True)
        else:
            profile = demo_profile() if args.profile == 'bench' else Profile.load(args.profile)
        if args.web:
            from .web_peer import run
            run(args.host, args.port, profile, open_browser=not args.no_browser)
            return
        with BoatServer((args.host, args.port), profile) as server:
            host, port = server.server_address
            print(f'V1.1 模拟艇 TCP {host}:{port}，按 Ctrl+C 结束', flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, TypeError, OverflowError) as exc:
        parser.exit(1, f'模拟艇服务启动失败：{exc}\n')


if __name__ == '__main__':
    main()
