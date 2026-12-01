#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check real BusyBox DNS traffic in a disposable Linux network namespace."""
import ipaddress
import json
import os
from pathlib import Path
import selectors
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile


def serve():
    selector = selectors.DefaultSelector()
    for address in ['127.0.0.1', '100.100.100.100']:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind((address, 53))
        selector.register(sock, selectors.EVENT_READ, address)
    print('READY', flush=True)
    while True:
        for key, _ in selector.select():
            packet, peer = key.fileobj.recvfrom(4096)
            offset, labels = 12, []
            while packet[offset]:
                length = packet[offset]
                labels.append(packet[offset + 1:offset + 1 + length].decode('ascii'))
                offset += length + 1
            end = offset + 5
            name = '.'.join(labels)
            missing = name == 'missing.fixture.test'
            wrong = name == 'wrong.fixture.test' and key.data == '127.0.0.1'
            answer = b'' if missing else b'\xc0\x0c' + struct.pack('!HHIH', 1, 1, 30, 4) + ipaddress.ip_address('192.0.2.77' if wrong else '192.0.2.2').packed
            header = packet[:2] + struct.pack('!HHHHH', 0x8183 if missing else 0x8180, 1, 0 if missing else 1, 0, 0)
            key.fileobj.sendto(header + packet[12:end] + answer, peer)


def main():
    if os.geteuid() != 0:
        raise SystemExit('Run only on the isolated Linux CI runner with sudo')
    namespace = 'prowrt-dns-' + str(os.getpid())
    helper = Path(__file__).resolve().parents[1] / 'sources/full/package/custom/luci-app-tailscale/root/usr/sbin/tailscale_dns_diagnostics'
    server = None
    subprocess.run(['ip', 'netns', 'add', namespace], check=True)
    try:
        subprocess.run(['ip', '-n', namespace, 'link', 'set', 'lo', 'up'], check=True)
        subprocess.run(['ip', '-n', namespace, 'addr', 'add', '100.100.100.100/32', 'dev', 'lo'], check=True)
        server = subprocess.Popen(['ip', 'netns', 'exec', namespace, sys.executable, __file__, '--serve'], stdout=subprocess.PIPE, text=True, start_new_session=True)
        with selectors.DefaultSelector() as ready:
            ready.register(server.stdout, selectors.EVENT_READ)
            assert ready.select(timeout=5), 'DNS fixture failed to start'
        assert server.stdout.readline().strip() == 'READY'
        with tempfile.TemporaryDirectory(prefix='prowrt-dns-busybox-') as temporary:
            lookup = Path(temporary) / 'lookup'
            lookup.write_text('#!/bin/sh\nexec ' + shutil.which('busybox') + ' nslookup "$@"\n')
            lookup.chmod(0o755)
            env = dict(os.environ, NSLOOKUP_BIN=str(lookup))
            for name, expected_state in [('host.fixture.test', 'expected_address_present'), ('wrong.fixture.test', 'unexpected_answer'), ('missing.fixture.test', 'query_failed')]:
                result = json.loads(subprocess.check_output(['ip', 'netns', 'exec', namespace, str(helper), 'probe', name, '192.0.2.2'], env=env, text=True, timeout=10))
                assert result['local_dns']['state'] == expected_state, result
                assert result['tailnet']['state'] == ('query_failed' if name.startswith('missing.') else 'expected_address_present'), result
        print(json.dumps({'status': 'passed', 'fixture': 'disposable Linux DNS namespace', 'actualBusyboxUdpQueries': True, 'matchingMismatchAndNxdomain': True, 'actualHeadscaleTest': False}))
    finally:
        if server is not None:
            if server.poll() is None:
                os.killpg(server.pid, signal.SIGTERM)
            server.wait(timeout=5)
        subprocess.run(['ip', 'netns', 'del', namespace], check=True)


if __name__ == '__main__':
    serve() if '--serve' in sys.argv else main()
