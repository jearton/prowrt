#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply ProWrt's reviewed service navigation after native status integration."""
import hashlib
import json
from pathlib import Path
import sys

MENU_SHA256 = '8490166253a477e5755c053d6eb76b025c3d6f89c0016b41b6d54de8e2237faa'


def prepare(luci):
    module = luci / 'modules/luci-base'
    path = module / 'root/usr/share/luci/menu.d/luci-base.json'
    if hashlib.sha256(path.read_bytes()).hexdigest() != MENU_SHA256:
        raise ValueError('Review changed upstream LuCI base navigation')
    menu = json.loads(path.read_text())
    if menu.get('admin/vpn') != {
            'title': 'VPN', 'order': 70,
            'action': {'type': 'firstchild', 'recurse': True}}:
        raise ValueError('Review changed VPN category')
    recipe = module / 'Makefile'
    text = recipe.read_text()
    version = 'PKG_VERSION:=26.288.56989~75a306d\nPKG_RELEASE:=2'
    if text.count(version) != 1:
        raise ValueError('Apply pinned native LuCI integrations before navigation')
    # The built-in Tailscale views now live under Services; WireGuard uses
    # Network/Interfaces. Untitled legacy aliases do not need a visible category.
    del menu['admin/vpn']
    path.write_text(json.dumps(menu, ensure_ascii=False, indent='\t') + '\n')
    recipe.write_text(text.replace(version, version[:-1] + '3', 1))
    print('Prepared LuCI base r3: no standalone VPN category; service views preserved')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: prepare-luci-navigation.py LUCI_FEED_DIRECTORY')
    prepare(Path(sys.argv[1]).resolve())
