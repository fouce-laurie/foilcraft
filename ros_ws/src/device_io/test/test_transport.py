from pathlib import Path
import socket
import sys
import time
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from device_io.io_common import NetworkLink


def until(callback,timeout=2.):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        result=callback()
        if result:return result
        time.sleep(.002)
    raise AssertionError('transport deadline')


class TransportTests(unittest.TestCase):
    def test_udp_source_filter_and_bidirectional(self):
        peer=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);peer.bind(('127.0.0.1',0));peer.settimeout(1.)
        spoof=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);spoof.bind(('127.0.0.1',0))
        link=NetworkLink(dict(enabled=True,mode='udp',bind_host='127.0.0.1',bind_port=0,
                              peer_host='127.0.0.1',peer_port=peer.getsockname()[1]))
        try:
            link.poll();address=link.sock.getsockname()
            spoof.sendto(b'bad',address);peer.sendto(b'good',address)
            self.assertEqual(until(link.poll),[b'good']);self.assertEqual(link.rejected_peers,1)
            self.assertTrue(link.send(b'command'));self.assertEqual(peer.recvfrom(100)[0],b'command')
            self.assertFalse(link.send(b'x'*8193))
        finally:link.close();peer.close();spoof.close()
    def test_tcp_split_reconnect_no_replay(self):
        server=socket.socket();server.bind(('127.0.0.1',0));server.listen();server.settimeout(1.)
        link=NetworkLink(dict(enabled=True,mode='tcp_client',bind_host='127.0.0.1',bind_port=0,
                              peer_host='127.0.0.1',peer_port=server.getsockname()[1],reconnect_sec=.05))
        conn=None;new=None
        try:
            link.poll();conn,_=server.accept();conn.settimeout(.1)
            until(lambda:(link.poll(),link.connected)[1]);generation=link.generation
            conn.sendall(b'part1');self.assertEqual(until(link.poll),[b'part1'])
            self.assertTrue(link.send(b'live'));self.assertEqual(conn.recv(100),b'live')
            conn.close();conn=None;until(lambda:(link.poll(),not link.connected)[1])
            self.assertFalse(link.send(b'obsolete'))
            until(lambda:(link.poll(),link.connected)[1]);new,_=server.accept();new.settimeout(.08)
            until(lambda:(link.poll(),link.connected)[1]);self.assertGreater(link.generation,generation)
            with self.assertRaises(socket.timeout):new.recv(100)
            new.sendall(b'new');self.assertEqual(until(link.poll),[b'new'])
        finally:
            link.close();server.close()
            if conn:conn.close()
            if new:new.close()
    def test_no_endpoint_activity_when_disabled(self):
        link=NetworkLink(dict(enabled=False,mode='udp',peer_host='127.0.0.1',peer_port=1))
        self.assertEqual(link.poll(),[]);self.assertIsNone(link.sock);self.assertFalse(link.send(b'cmd'))
    def test_invalid_endpoint(self):
        with self.assertRaises(ValueError):NetworkLink(dict(mode='udp',peer_host='not-a-numeric-ip',peer_port=100))
        with self.assertRaises(ValueError):NetworkLink(dict(mode='udp',peer_host='127.0.0.1',peer_port=0))

if __name__=='__main__':unittest.main()
