#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Real services on a disposable Linux CI Docker network; never production."""
import json, os, secrets, shutil, subprocess, tempfile, time, urllib.request, urllib.parse
from pathlib import Path

IMAGES = {'hs': 'ghcr.io/juanfont/headscale:0.29.8@sha256:f549a444481d7ab0ad8b506a7ee43cadb00001a20fbaec34b56f8ccb136735e0', 'ts': 'tailscale/tailscale:v1.104.7@sha256:72c1e19e0aedca96b8533bbb0b4368564410ff20b17e53b804eb6c1f04a31be4', 'dns': 'technitium/dns-server:15.6.2@sha256:1d5330f216d7e3bbe2192a73d114de61ca7c45800238e570cb22a6e86b7a892f'}
ROOT = Path(__file__).resolve().parents[1]

def run(*args, timeout=90):
    p = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
    if p.returncode: raise RuntimeError('command failed: '+args[0]+' '+args[1]+' (private output withheld)')
    return p.stdout

def wait_for(fn, description):
    for _ in range(60):
        try:
            value = fn()
            if value: return value
        except Exception: pass
        time.sleep(1)
    raise RuntimeError('Timed out: '+description)

def main():
    if not os.environ.get('CI') or os.uname().sysname != 'Linux':
        raise SystemExit('This fixture runs only on the disposable Linux CI runner')
    prefix = 'prowrt-dns-'+secrets.token_hex(4)
    names={k:prefix+'-'+k for k in IMAGES}
    created=[]; token=None
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with tempfile.TemporaryDirectory(prefix=prefix) as tmp:
        directory=Path(tmp)
        try:
            digests={}
            for key,image in IMAGES.items():
                run('docker','pull',image,timeout=180)
                digests[key]=json.loads(run('docker','inspect',image))[0]['RepoDigests']
            print('Images verified; starting isolated services',flush=True)
            run('docker','network','create',prefix)
            config={'server_url':'http://hs:8080','listen_addr':'0.0.0.0:8080',
                'noise':{'private_key_path':'/var/lib/headscale/noise.key'},
                'prefixes':{'v4':'100.64.0.0/10','v6':'fd7a:115c:a1e0::/48'},
                'database':{'type':'sqlite','sqlite':{'path':'/var/lib/headscale/db.sqlite'}},
                'derp':{'urls':['https://controlplane.tailscale.com/derpmap/default'],'auto_update_enabled':False},
                'dns':{'magic_dns':True,'base_domain':'fixture.test','override_local_dns':False,
                    'nameservers':{'global':[],'split':{}},'extra_records':[
                        {'name':'service.internal.fixture.test','type':'A','value':'192.0.2.12'},
                        {'name':'uncached.internal.fixture.test','type':'A','value':'192.0.2.13'}]},
                'unix_socket':'/var/run/headscale/headscale.sock','unix_socket_permission':'0770',
                'log':{'level':'warn'}}
            (directory/'config.yaml').write_text(json.dumps(config))
            run('docker','run','-d','--name',names['hs'],'--network',prefix,'--network-alias','hs','-v',str(directory/'config.yaml')+':/etc/headscale/config.yaml:ro',IMAGES['hs'],'serve');created.append(names['hs'])
            wait_for(lambda: run('docker','exec',names['hs'],'headscale','users','list','--output','json'), 'Headscale startup')
            user=json.loads(run('docker','exec',names['hs'],'headscale','users','create','fixture','--output','json'))
            key=json.loads(run('docker','exec',names['hs'],'headscale','preauthkeys','create','--user',str(user['id']),'--output','json'))['key']
            run('docker','run','-d','--name',names['ts'],'--network',prefix,'--cap-add','NET_ADMIN','--device','/dev/net/tun','-p','127.0.0.1:15380:5380','--entrypoint','sh',IMAGES['ts'],'-c','sleep infinity');created.append(names['ts'])
            def ts(*args): return run('docker','exec',names['ts'],'tailscale','--socket=/tmp/fixture.sock',*args)
            def start(): run('docker','exec','-d',names['ts'],'tailscaled','--socket=/tmp/fixture.sock','--state=/tmp/fixture.state','--tun=tailscale0')
            start()
            wait_for(lambda: ts('status','--json'),'tailscaled socket')
            ts('up','--login-server=http://hs:8080','--authkey='+key,'--accept-dns=false','--hostname=fixture-router')
            key=None
            def online():
                state=json.loads(ts('status','--json'))
                return state if state.get('BackendState')=='Running' else None
            state=wait_for(online,'isolated node registration')
            print('Isolated node registered',flush=True)
            assert json.loads(ts('debug','prefs'))['CorpDNS'] is False
            password=secrets.token_urlsafe(24)
            (directory/'dns.env').write_text('DNS_SERVER_ADMIN_PASSWORD='+password+'\nDNS_SERVER_RECURSION=Allow\nDNS_SERVER_DNSSEC_VALIDATION=false\n')
            (directory/'dns.env').chmod(0o600)
            run('docker','run','-d','--name',names['dns'],'--network','container:'+names['ts'],'--env-file',str(directory/'dns.env'),IMAGES['dns']);created.append(names['dns'])
            def api(path, **values):
                data=urllib.parse.urlencode(values).encode()
                headers={'Authorization':'Bearer '+token} if token else {}
                req=urllib.request.Request('http://127.0.0.1:15380/api/'+path,data=data,headers=headers)
                with opener.open(req,timeout=8) as r: obj=json.load(r)
                if obj.get('status')!='ok': raise RuntimeError('Technitium API rejected '+path)
                return obj
            token=wait_for(lambda: api('user/login',user='admin',**{'pass':password}).get('token'),'Technitium login')
            password=None
            api('settings/set',forwarders='127.0.0.1:7874',forwarderProtocol='Udp',dnssecValidation='false',forwarderRetries=1,forwarderTimeout=1000)
            api('zones/create',zone='fixture.test',type='Forwarder',forwarder='100.100.100.100',protocol='Udp')
            api('zones/create',zone='local.fixture.test',type='Primary')
            api('zones/records/add',zone='local.fixture.test',domain='local.fixture.test',type='A',ipAddress='192.0.2.14')
            def configuration(value):
                # Native query activity updates this runtime timestamp; it is not a setting.
                if isinstance(value,dict): return {k:configuration(v) for k,v in value.items() if k!='lastUsedOn'}
                if isinstance(value,list): return [configuration(v) for v in value]
                return value
            def baseline():
                settings=api('settings/get')['response']
                return {'forwarders':settings['forwarders'],'protocol':settings['forwarderProtocol'],
                    'zones':api('zones/list')['response']['zones'],
                    'records':configuration(api('zones/records/get',domain='fixture.test')['response'])}
            before=baseline()
            print('Native conditional zone configured',flush=True)
            # Invoke the unchanged product helper, using actual commands inside the node's namespace.
            wrappers={'UCI_BIN':"printf '0\\n'",'TAILSCALE_BIN':'exec docker exec '+names['ts']+' tailscale --socket=/tmp/fixture.sock "$@"',
                      'NSLOOKUP_BIN':'exec docker exec '+names['ts']+' nslookup "$@"'}
            env=os.environ.copy()
            for variable,source in wrappers.items():
                file=directory/variable;file.write_text('#!/bin/sh\n'+source+'\n');file.chmod(0o755);env[variable]=str(file)
            helper=ROOT/'sources/full/package/custom/luci-app-tailscale/root/usr/sbin/tailscale_dns_diagnostics'
            def probe(name,ip):
                return json.loads(subprocess.check_output([str(helper),'probe',name,ip],env=env,text=True,timeout=12))
            status=json.loads(subprocess.check_output([str(helper),'status'],env=env,text=True))
            assert status['effective_accept_dns']=='false' and status['magic_dns_suffix']=='fixture.test'
            for _ in range(2):
                result=probe('service.internal.fixture.test','192.0.2.12')
                assert all(result[x]['state']=='expected_address_present' for x in ['tailnet','local_dns']),result
            self_name=state['Self']['DNSName'].rstrip('.')
            result=probe(self_name,state['Self']['TailscaleIPs'][0])
            assert all(result[x]['state']=='expected_address_present' for x in ['tailnet','local_dns']),result
            run('docker','exec',names['ts'],'pkill','-x','tailscaled')
            result=probe('uncached.internal.fixture.test','192.0.2.13')
            assert result['local_dns']['state']=='query_failed',result
            local=probe('local.fixture.test','192.0.2.14')
            assert local['local_dns']['state']=='expected_address_present',local
            after=baseline()
            assert after==before,json.dumps({'before':before,'after':after})
            start();wait_for(online,'node recovery without re-enrollment')
            api('cache/flush')
            result=probe('service.internal.fixture.test','192.0.2.12')
            assert all(result[x]['state']=='expected_address_present' for x in ['tailnet','local_dns']),result
            assert baseline()==before
            print(json.dumps({'status':'passed','scope':'isolated real Headscale/Tailscale/Technitium services','images':digests,
                'acceptDnsFalse':True,'magicDnsAndExtraRecord':True,'coldAndWarmQueries':True,'uncachedFailureWhenDisconnected':True,
                'localZoneSurvives':True,'globalForwardersAndConditionalZoneUnchanged':True,'recoveryWithoutReEnrollment':True,'productionModified':False}))
        finally:
            for name in reversed(created):
                subprocess.run(['docker','rm','-f',name],capture_output=True,check=True)
                assert subprocess.run(['docker','inspect',name],capture_output=True).returncode != 0
            subprocess.run(['docker','network','rm',prefix],capture_output=True)
            assert subprocess.run(['docker','network','inspect',prefix],capture_output=True).returncode != 0

if __name__=='__main__': main()
