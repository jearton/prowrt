#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check application filtering and Tailscale service navigation on the new image."""
import argparse
import json
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path, help='Private directory containing http.cookies')
    parser.add_argument('--base', default='http://192.168.1.1')
    args = parser.parse_args()
    base = args.base.rstrip('/')
    origin = urllib.parse.urlsplit(base)
    if origin.scheme != 'http' or not origin.hostname or origin.path:
        raise ValueError('Use the isolated HTTP LuCI origin')
    # curl writes HttpOnly cookies with a comment-like prefix; retain those.
    cookies = []
    for line in (args.directory / 'http.cookies').read_text().splitlines():
        if line.startswith('#HttpOnly_'):
            line = line[len('#HttpOnly_'):]
        if not line or line.startswith('#'):
            continue
        fields = line.split('\t')
        if len(fields) == 7 and fields[5] == 'sysauth_http':
            cookies.append(fields[5] + '=' + fields[6])
    if len(cookies) != 1:
        raise ValueError('Expected one private authenticated LuCI test session')
    browser = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def fetch(path, authenticated=True):
        headers = {'Accept-Language': 'zh-CN,zh;q=0.9'}
        if authenticated:
            headers['Cookie'] = cookies[0]
        request = urllib.request.Request(base + '/cgi-bin/luci/' + path, headers=headers)
        try:
            with browser.open(request, timeout=20) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            return error.code, error.read()

    for route in ('admin/services/oaf', 'admin/services/appfilter'):
        status, body = fetch(route)
        assert status == 200, f'Authenticated {route}: HTTP {status}'
        assert b'Unhandled exception' not in body and b'oaf/' in body, route
        status, body = fetch(route, authenticated=False)
        assert status in (401, 403) or (status == 200 and b'luci_password' in body), \
            f'Anonymous application-filter page was not login protected: {route}'

    for suffix in ('', '/setting', '/interface', '/peers', '/dns', '/log'):
        for prefix in ('admin/services/tailscale', 'admin/vpn/tailscale'):
            route = prefix + suffix
            status, body = fetch(route)
            assert status == 200 and b'tailscale/' in body, \
                f'Authenticated Tailscale view failed: {route} (HTTP {status})'
            assert b'Unhandled exception' not in body, route
            status, body = fetch(route, authenticated=False)
            assert status in (401, 403) or (status == 200 and b'luci_password' in body), \
                f'Anonymous Tailscale view was not login protected: {route}'

    status, body = fetch('admin/menu')
    assert status == 200, 'Authenticated LuCI menu request failed'
    menu = json.loads(body)
    matches = []
    tailscale_matches = []

    def visit(node, trail=()):
        if isinstance(node, dict):
            for name, value in node.items():
                if name == 'oaf' and isinstance(value, dict) and value.get('title'):
                    matches.append(value)
                if name == 'appfilter' and isinstance(value, dict):
                    assert not value.get('title'), 'Legacy URL created a duplicate menu'
                if name == 'vpn' and isinstance(value, dict):
                    assert not value.get('title'), 'Standalone VPN category is still visible'
                if name == 'tailscale' and isinstance(value, dict) and value.get('title'):
                    logical_path = tuple(part for part in trail + (name,) if part != 'children')
                    assert logical_path[-3:] == ('admin', 'services', 'tailscale')
                    tailscale_matches.append(value)
                visit(value, trail + (name,))
        elif isinstance(node, list):
            for value in node:
                visit(value, trail)

    visit(menu)
    assert len(matches) == 1, 'Expected one native application-filter menu entry'
    # menu_json returns source titles; translation is applied by the browser.
    assert matches[0]['title'] in ('App Filter', '应用过滤'), matches[0]['title']
    assert len(tailscale_matches) == 1 and tailscale_matches[0]['title'] == 'Tailscale'

    def dns_status_rpc(authenticated):
        session = cookies[0].split('=', 1)[1] if authenticated else '0' * 32
        data = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'call',
                           'params': [session, 'luci.tailscale', 'dns_integration_status', {}]}).encode()
        request = urllib.request.Request(base + '/ubus', data=data,
                                         headers={'Content-Type': 'application/json'})
        try:
            with browser.open(request, timeout=15) as response:
                return response.status, json.load(response)
        except urllib.error.HTTPError as error:
            return error.code, {}

    status, payload = dns_status_rpc(True)
    assert status == 200 and payload.get('result', [1])[0] == 0, 'Authenticated DNS status RPC failed'
    diagnostic = payload['result'][1]
    assert diagnostic.get('code') == 0 and diagnostic.get('configuration_inspected') is False
    assert set(diagnostic) == {'code', 'configured_accept_dns', 'effective_accept_dns',
                               'legacy_adguard_switch', 'backend_state', 'magic_dns_suffix',
                               'configuration_inspected', 'query_type'}, 'Unexpected DNS status fields'
    status, payload = dns_status_rpc(False)
    assert status in (401, 403) or (status == 200 and (
        payload.get('error') or payload.get('result', [1])[0] != 0)), 'Anonymous DNS status RPC was allowed'
    result = {'status': 'passed', 'nativeRoute': 'admin/services/oaf',
              'legacyRoute': 'admin/services/appfilter', 'singleMenu': True,
              'menuTitle': matches[0]['title'], 'anonymousDenied': True,
              'tailscaleServicesMenu': True, 'tailscaleAllTabsAndLegacyAliases': True,
              'tailscaleDnsStatusAuthenticatedOnly': True,
              'standaloneVpnMenuRemoved': True}
    (args.directory / 'appfilter-result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
