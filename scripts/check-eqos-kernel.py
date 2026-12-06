#!/usr/bin/env python3
"""Run exact generated rules on disposable Linux namespaces; no live interfaces."""
import json,os,pathlib,subprocess,sys,tempfile,time
repo=pathlib.Path(__file__).resolve().parents[1]
def run(*args,**kwargs):return subprocess.run(args,check=True,text=True,**kwargs)
with tempfile.TemporaryDirectory() as tmp:
    out=pathlib.Path(tmp);ns='prowrt-eqos-'+str(os.getpid());children=[ns+'-a',ns+'-b',ns+'-x'];created=[];servers=[]
    try:
        run('lua5.1',str(repo/'tests/eqos/policy.lua'),str(repo),str(out/'rules.tc'))
        for name in [ns,*children]:run('ip','netns','add',name);created.append(name);run('ip','-n',name,'link','set','lo','up')
        def router(*args,**kw):return run('ip','netns','exec',ns,*args,**kw)
        router('ip','link','add','br-test','type','bridge');router('ip','link','set','br-test','up')
        for address in ['10.40.0.1/23','172.19.2.1/24']:router('ip','addr','add',address,'dev','br-test')
        router('ip','addr','add','198.19.255.1/32','dev','lo');router('ip','link','add','prowrt-eqos-up','type','ifb');router('ip','link','set','prowrt-eqos-up','up')
        for i,(name,address,gate) in enumerate(zip(children,['10.40.0.2/23','172.19.2.2/24','10.40.0.4/23'],['10.40.0.1','172.19.2.1','10.40.0.1'])):
            router('ip','link','add','r'+str(i),'type','veth','peer','name','c'+str(i));router('ip','link','set','c'+str(i),'netns',name)
            router('ip','link','set','r'+str(i),'master','br-test');router('ip','link','set','r'+str(i),'up')
            run('ip','-n',name,'addr','add',address,'dev','c'+str(i));run('ip','-n',name,'link','set','c'+str(i),'up');run('ip','-n',name,'route','add','default','via',gate)
            servers.append(subprocess.Popen(['ip','netns','exec',ns,'iperf3','-s','-B','198.19.255.1','-p',str(5201+i)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
        router('tc','-batch',str(out/'rules.tc'));time.sleep(1)
        # Two hosts concurrently, each bidirectional. Aggregate must exceed one cap.
        streams=[]
        for i,name in enumerate(children[:2]):
            f=(out/f'limited{i}.json').open('w');p=subprocess.Popen(['ip','netns','exec',name,'iperf3','-c','198.19.255.1','-p',str(5201+i),'--bidir','-t','8','-O','1','-J'],stdout=f);streams.append((p,f))
        for p,f in streams:assert p.wait(timeout=25)==0;f.close()
        def speeds(path):
            d=json.loads(path.read_text());assert 'error' not in d,d.get('error')
            return [d['end'][key]['bits_per_second']/1e6 for key in ['sum_received','sum_received_bidir_reverse']]
        rates=[speeds(out/f'limited{i}.json') for i in range(2)]
        for pair in rates:
            assert all(28<=v<=48 for v in pair),rates
        assert all(sum(p[d] for p in rates)>60 for d in [0,1]),rates
        with (out/'excluded.json').open('w') as f:run('ip','netns','exec',children[2],'iperf3','-c','198.19.255.1','-p','5203','--bidir','-b','150M','-t','5','-O','1','-J',stdout=f)
        excluded=speeds(out/'excluded.json');assert all(v>80 for v in excluded),excluded
        servers.append(subprocess.Popen(['ip','netns','exec',ns,'iperf3','-s','-B','10.40.0.1','-p','5300'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL));time.sleep(.3)
        with (out/'private.json').open('w') as f:run('ip','netns','exec',children[0],'iperf3','-c','10.40.0.1','-p','5300','--bidir','-b','150M','-t','5','-O','1','-J',stdout=f)
        private=speeds(out/'private.json');assert all(v>80 for v in private),private
        print(json.dumps({'status':'passed','generatedAddresses':1783,'perIpLimitMbps':40,'twoConcurrentIpMbps':rates,'excludedIpMbps':excluded,'privatePeerMbps':private,'productionInterfacesTouched':False}),flush=True)
    finally:
        for p in servers:p.terminate()
        for name in reversed(created):
            pids=subprocess.run(['ip','netns','pids',name],capture_output=True,text=True).stdout.split()
            for pid in pids:subprocess.run(['kill',pid],stderr=subprocess.DEVNULL)
            subprocess.run(['ip','netns','del',name],check=True)
        assert not any(name in subprocess.check_output(['ip','netns','list'],text=True) for name in created)
