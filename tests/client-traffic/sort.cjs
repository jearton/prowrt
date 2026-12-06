const fs=require('fs'),vm=require('vm'),assert=require('assert');
const ctx={window:{prowrtDevices:{}}};vm.runInNewContext(fs.readFileSync('packages/client-traffic/sort.js','utf8'),ctx);
const m=ctx.window.prowrtTraffic;
const rows=[{ip:'10.1.1.2',uploadBytesPerSecond:999,uploadSpeedStr:'999 B/s'},{ip:'10.1.1.3',uploadBytesPerSecond:10240,uploadSpeedStr:'10 KiB/s'},{ip:'10.1.1.4',uploadBytesPerSecond:null,uploadSpeedStr:'99 GiB/s'},{ip:'10.1.1.5',uploadBytesPerSecond:0,uploadSpeedStr:'0 B/s'}];
assert.equal(m.sorted(rows,'uploadSpeedStr',-1).map(r=>r.ip).join(','),'10.1.1.3,10.1.1.2,10.1.1.5,10.1.1.4');
assert.equal(m.sorted(rows,'uploadSpeedStr',1).map(r=>r.ip).join(','),'10.1.1.5,10.1.1.2,10.1.1.3,10.1.1.4');
assert.equal(rows[0].ip,'10.1.1.2');assert.equal(m.allowed({prop:'uploadSpeedStr'}),false);assert.equal(m.allowed({prop:'uploadSpeedStr',trafficSortable:true}),true);
console.log('PASS: raw numeric sorting, missing last both ways, stable input');
