#!/usr/bin/env python3
"""Exercise the real helper/RPC entrypoint with bounded, hostile DNS fixtures."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / 'sources/full/package/custom/luci-app-tailscale'
HELPER = PKG / 'root/usr/sbin/tailscale_dns_diagnostics'
RPC = PKG / 'root/usr/libexec/rpcd/luci.tailscale'


class Diagnostics(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)
        self.env = os.environ.copy()
        self.env['DNS_DIAGNOSTICS_BIN'] = str(HELPER)
        self.env['QUERY_LOG'] = str(self.directory / 'queries')
        self.tool('UCI_BIN', '''case "$*" in
          '-q get tailscale.settings.accept_dns') echo 0 ;;
          '-q get tailscale.settings.adguard_dns_switch_enabled') echo 0 ;;
          *) echo 'unexpected UCI write' >&2; exit 9 ;;
        esac''')
        self.tool('TAILSCALE_BIN', '''case "$*" in
          'debug prefs') echo '{"CorpDNS":false,"PrivateKey":"PRIVATE-SENTINEL"}' ;;
          'status --json') echo '{"BackendState":"Running","MagicDNSSuffix":"fixture.test","Peer":{"private":"PRIVATE-SENTINEL"}}' ;;
          *) echo 'unexpected Tailscale mutation' >&2; exit 9 ;;
        esac''')
        self.tool('NSLOOKUP_BIN', '''
          printf '%s\\n' "$*" >>"$QUERY_LOG"
          [ "$1" = '-type=A' ] || exit 9
          case "${FIXTURE:-match}" in
            timeout) sleep 30; exit 1 ;;
            failed) echo 'NXDOMAIN'; exit 1 ;;
          esac
          printf 'Server: %s\\nAddress: %s#53\\n\\n' "$3" "$3"
          [ "${FIXTURE:-match}" != server_only ] || exit 0
          echo 'Non-authoritative answer:'
          echo "Name: $2"
          case "${FIXTURE:-match}" in
            mismatch) echo 'Address: 192.0.2.77' ;;
            ipv6) echo 'Address: 2001:db8::1' ;;
            busybox) echo 'Address 1: 192.0.2.2'; echo 'Address 2: 192.0.2.3' ;;
            excessive) seq 1 65 | while read n; do echo "Address: 192.0.2.$n"; done ;;
            *) echo 'Address: 192.0.2.2'; echo 'Address: 192.0.2.3'; echo 'Address: 192.0.2.2' ;;
          esac''')

    def tool(self, variable, source):
        p = self.directory / variable
        p.write_text('#!/bin/sh\nset -eu\n' + source + '\n')
        p.chmod(0o755)
        self.env[variable] = str(p)

    def rpc(self, method, request=None, **env):
        proc = subprocess.run([str(RPC), 'call', method],
                              input=json.dumps(request or {}), text=True,
                              capture_output=True, env=dict(self.env, **env), timeout=12)
        return proc, json.loads(proc.stdout)

    def test_status_is_read_only_and_private_prefs_are_not_returned(self):
        proc, result = self.rpc('dns_integration_status')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(result['effective_accept_dns'], 'false')
        self.assertEqual(result['magic_dns_suffix'], 'fixture.test')
        self.assertFalse(result['configuration_inspected'])
        self.assertNotIn('PRIVATE-SENTINEL', proc.stdout)
        self.assertFalse((self.directory / 'queries').exists())

    def test_missing_daemon_does_not_claim_effective_dns_setting(self):
        self.tool('TAILSCALE_BIN', 'exit 1')
        _, result = self.rpc('dns_integration_status')
        self.assertEqual(result['effective_accept_dns'], 'unknown')
        self.assertEqual(result['backend_state'], 'unknown')

    def test_multiple_records_and_fixed_resolvers(self):
        for fixture in ['match', 'busybox']:
            with self.subTest(fixture=fixture):
                _, result = self.rpc('dns_integration_query', {'domain': 'host.fixture.test', 'expected_ipv4': '192.0.2.3'}, FIXTURE=fixture)
                for name in ['tailnet', 'local_dns']:
                    self.assertEqual(result[name]['state'], 'expected_address_present')
                    self.assertEqual(result[name]['addresses'], ['192.0.2.2', '192.0.2.3'])
                self.assertFalse(result['configuration_inspected'])
        calls = (self.directory / 'queries').read_text().splitlines()
        self.assertEqual(calls, ['-type=A host.fixture.test 100.100.100.100', '-type=A host.fixture.test 127.0.0.1'] * 2)

    def test_server_address_must_never_count_as_answer(self):
        _, result = self.rpc('dns_integration_query', {'domain': 'host.fixture.test', 'expected_ipv4': '100.100.100.100'}, FIXTURE='server_only')
        self.assertEqual(result['tailnet']['state'], 'unexpected_answer')
        self.assertEqual(result['tailnet']['addresses'], [])

    def test_negative_mismatch_and_truncated_answers(self):
        for fixture, state in [('failed', 'query_failed'), ('mismatch', 'unexpected_answer'), ('ipv6', 'unexpected_answer'), ('excessive', 'answer_limit')]:
            _, result = self.rpc('dns_integration_query', {'domain': 'host.fixture.test', 'expected_ipv4': '192.0.2.2'}, FIXTURE=fixture)
            self.assertEqual(result['local_dns']['state'], state)
            self.assertLessEqual(len(result['local_dns']['addresses']), 64)

    def test_timeout_is_bounded_and_distinct_from_authentication(self):
        started = time.monotonic()
        proc, result = self.rpc('dns_integration_query', {'domain': 'host.fixture.test', 'expected_ipv4': '192.0.2.2'}, FIXTURE='timeout')
        self.assertLess(time.monotonic() - started, 9)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(result['tailnet']['state'], 'query_failed')
        self.assertEqual(result['local_dns']['state'], 'query_failed')
        self.assertEqual(result['code'], 0)

    def test_invalid_input_does_not_start_queries(self):
        bad = [
            {'domain': '-type=TXT', 'expected_ipv4': '192.0.2.2'},
            {'domain': 'a.test\nset', 'expected_ipv4': '192.0.2.2'},
            {'domain': '$(touch x).test', 'expected_ipv4': '192.0.2.2'},
            {'domain': 'x..test', 'expected_ipv4': '192.0.2.2'},
            {'domain': 'a' * 64 + '.test', 'expected_ipv4': '192.0.2.2'},
            {'domain': '127.0.0.1', 'expected_ipv4': '192.0.2.2'},
            {'domain': 'x.test', 'expected_ipv4': '192.0.2.2;exit'},
            {'domain': 'x.test', 'expected_ipv4': '999.0.0.1'},
            {'domain': 'x.test', 'expected_ipv4': '01.0.0.1'},
            {'domain': ['x.test'], 'expected_ipv4': '192.0.2.2'}
        ]
        for value in bad:
            with self.subTest(value=value):
                proc, result = self.rpc('dns_integration_query', value)
                self.assertNotEqual(proc.returncode, 0)
                self.assertEqual(result['code'], 2)
        self.assertFalse((self.directory / 'queries').exists())

    def test_acl_and_menu_remain_authenticated_and_read_only(self):
        acl = json.loads((PKG / 'root/usr/share/rpcd/acl.d/luci-app-tailscale.json').read_text())['luci-app-tailscale']
        for method in ['dns_integration_status', 'dns_integration_query']:
            self.assertIn(method, acl['read']['ubus']['luci.tailscale'])
            self.assertNotIn(method, acl['write']['ubus']['luci.tailscale'])
        menu = json.loads((PKG / 'root/usr/share/luci/menu.d/luci-app-tailscale.json').read_text())
        self.assertEqual(menu['admin/services/tailscale']['depends']['acl'], ['luci-app-tailscale'])
        self.assertEqual(menu['admin/services/tailscale/dns']['action']['path'], 'tailscale/dns')
        self.assertNotIn('title', menu['admin/vpn/tailscale/dns'])


if __name__ == '__main__':
    unittest.main()
