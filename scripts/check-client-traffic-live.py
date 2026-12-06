#!/usr/bin/env python3
"""Check installed accounting, native EQoS lifecycle and HTTP ACL in a fresh VM."""
import importlib.util,json,pathlib,subprocess,sys,time,urllib.request,urllib.error
root=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('lan_vm',root/'lan-vm.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
directory=pathlib.Path(sys.argv[1]);guest=module.Guest(directory)
print(guest.run(r'''
apk info -v | grep -Fx prowrt-client-traffic-1.0.0-r1
apk info -v | grep -Fx luci-app-eqos-1.0.0-r1
apk info -v | grep -Fx nlbwmon-2025.06.02~29236be6-r4
test "$(uci -q get eqos.config.enabled)" = 0
test "$(uci -q get eqos.config.per_ip_default)" = 0
test "$(uci -q get prowrt_traffic.main.enabled)" = 1
/etc/init.d/prowrt-traffic status | grep -Fx running
pid=$(pidof nlbwmon)
tr '\000' ' ' < /proc/$pid/cmdline | grep -q -- '-r 5s'
test -e /tmp/prowrt-traffic/rates.json
# Validate the native lifecycle on an unused scope in the isolated test LAN.
cp /etc/config/eqos /tmp/eqos-before-client-test
# Disabled EQoS must not remove a foreign root during a selected ifup event.
tc qdisc add dev br-lan root handle 5e01: htb default 0
ACTION=ifup INTERFACE=lan DEVICE=br-lan /etc/hotplug.d/iface/10-eqos
tc qdisc show dev br-lan | grep -q '^qdisc htb 5e01: root'
uci set eqos.config.enabled=1
uci set eqos.config.per_ip_default=1
uci set eqos.config.sw_interface=lan
uci set eqos.config.upload=40
uci set eqos.config.download=50
uci add_list eqos.config.limited_network=198.18.4.0/29
uci commit eqos
if /etc/init.d/eqos reload;then echo 'Conflicting root accepted' >&2;exit 1;fi
tc qdisc show dev br-lan | grep -q '^qdisc htb 5e01: root'
tc qdisc del dev br-lan root
/etc/init.d/eqos reload
tc class show dev br-lan > /tmp/eqos-classes-before
test "$(grep -c '^class htb' /tmp/eqos-classes-before)" = 6
tc qdisc show dev br-lan | grep -q '^qdisc htb 7e01: root'
cp /var/run/prowrt-eqos/status.json /tmp/eqos-status-before
uci set eqos.config.upload=0
uci commit eqos
if /etc/init.d/eqos reload;then echo 'Invalid rate accepted' >&2;exit 1;fi
tc class show dev br-lan > /tmp/eqos-classes-after
cmp /tmp/eqos-classes-before /tmp/eqos-classes-after
cmp /tmp/eqos-status-before /var/run/prowrt-eqos/status.json
uci set eqos.config.upload=40
uci set eqos.config.enabled=0
uci commit eqos
/etc/init.d/eqos stop
! tc qdisc show dev br-lan | grep -q '^qdisc htb 7e01: root'
! ip link show prowrt-eqos-up >/dev/null 2>&1
cp /tmp/eqos-before-client-test /etc/config/eqos
uci changes eqos | grep -q . && exit 1 || true
'''),flush=True)
cookie=None
for line in (directory/'http.cookies').read_text().splitlines():
    if line.startswith('#HttpOnly_'):line=line[len('#HttpOnly_'):]
    if not line or line.startswith('#'):continue
    f=line.split('\t')
    if len(f)==7 and f[5]=='sysauth_http':cookie=f[5]+'='+f[6]
assert cookie
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def get(path,authenticated=True):
    headers={'Cookie':cookie} if authenticated else {}
    try:
        with opener.open(urllib.request.Request('http://192.168.1.1/cgi-bin/luci/'+path,headers=headers),timeout=15)as r:return r.status,r.read()
    except urllib.error.HTTPError as e:return e.code,e.read()
for route in ['admin/network/eqos','admin/network/prowrt_traffic']:
    code,body=get(route);assert code==200 and b'Unhandled exception'not in body,route
for route in ['admin/network/eqos_status','admin/network/prowrt_traffic_data','istore/lanctrl/speedsForDevices/']:
    code,body=get(route);assert code==200,(route,code,body[:200]);value=json.loads(body)
    if route.endswith('eqos_status'):assert value['enabled']is False and value['active']is False
    else:assert value['success']==0 and value['accounting']['source']=='nlbwmon',(route,value)
    code,body=get(route,False);assert code in [401,403]or(code==200 and b'luci_password'in body),(route,code)
# Real bytes: a synthetic non-private endpoint on the disposable guest, reached
# through the isolated LAN. Existing RFC1918/local-network accounting then records
# the test client; no WAN or physical interface is used.
guest.run("ip addr add 198.19.255.1/32 dev lo\nlua -e \"local seen=false;for _,a in ipairs(require('luci.prowrt_traffic').local_addresses())do if a=='198.19.255.1'then seen=true end end;assert(seen)\"\niperf3 -s -D -B 198.19.255.1 -p 5309 --pidfile /tmp/prowrt-traffic-iperf.pid")
subprocess.run(['ip','route','add','198.19.255.1/32','via','192.168.1.1'],check=True)
try:
    transfer=subprocess.Popen(['iperf3','-c','198.19.255.1','-p','5309','--bidir','-b','10M','-t','24','-J'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    deadline=time.monotonic()+21
    client=None
    while time.monotonic()<deadline:
        code,body=get('istore/lanctrl/speedsForDevices/');rates=json.loads(body)
        assert code==200,rates
        client=next((r for r in rates.get('result',[])if r['ip']=='192.168.1.2'),None)
        if client and client['uploadBytesPerSecond']>10000 and client['downloadBytesPerSecond']>10000:break
        time.sleep(1)
    assert client and client['uploadBytesPerSecond']>10000 and client['downloadBytesPerSecond']>10000,rates
    for key in ['uploadBytesPerSecond','downloadBytesPerSecond']:
        assert abs(sum(r[key] for r in rates['result'])-rates['accounting'][key])<.01
    output,error=transfer.communicate(timeout=20);assert transfer.returncode==0,error
    assert 'error'not in json.loads(output)
    code,body=get('istore/lanctrl/listDevices/');devices=json.loads(body)
    assert devices['success']==0 and any(r['ip']=='192.168.1.2' for r in devices['result']['devices'])
finally:
    guest.run('kill "$(cat /tmp/prowrt-traffic-iperf.pid)"\nip addr del 198.19.255.1/32 dev lo')
    subprocess.run(['ip','route','del','198.19.255.1/32','via','192.168.1.1'],check=True)
# Check the sampler expires, rather than freezing old rates.
guest.run('/etc/init.d/prowrt-traffic stop')
time.sleep(16)
code,body=get('istore/lanctrl/speedsForDevices/');value=json.loads(body);assert code==200 and value['success']!=0 and value['accounting']['ready']is False
guest.run('/etc/init.d/prowrt-traffic start')
print(json.dumps({'status':'passed','freshImageDefaults':True,'nativeEqosLifecycle':True,'disabledHotplugPreservedForeignQueue':True,'conflictingQueueRejected':True,'invalidReloadPreservedPolicy':True,'authenticatedApis':True,'anonymousDenied':True,'expiredRatesUnavailable':True,'realClientBidirectionalBytes':True,'ratesAndTotalsSameSource':True}),flush=True)
