local root=arg[1]or'.';package.path=root..'/sources/full/package/custom/prowrt-client-traffic/root/usr/lib/lua/?.lua;'..package.path
local M=require 'luci.prowrt_traffic'
local status={up=true,['ipv4-address']={{address='10.40.0.1',mask=23}}}
local s=M.scope({interface={'clients'},client_network={'172.19.2.0/24'},excluded_network={'10.40.1.128/25'}},function(n)assert(n=='clients');return status end,{'172.19.2.1','203.0.113.2'})
assert(M.client('10.40.1.2',s)and M.client('172.19.2.22',s))
assert(not M.client('10.40.0.1',s)and not M.client('172.19.2.1',s)and not M.client('203.0.113.2',s)and not M.client('10.40.1.200',s)and not M.client('8.8.8.8',s))
local function snap(t,up,down,more)
 local data={{'10.40.1.2',up,down},{'10.40.1.2',100,200},{'172.19.2.1',999999,999999}}
 if more then data[#data+1]={'172.19.2.22',more,more}end
 return M.snapshot({columns={'ip','tx_bytes','rx_bytes'},data=data},t,1000+t,s)
end
local a=snap(0,100,500);assert(a.hosts['10.40.1.2'].up==200 and a.hosts['10.40.1.2'].down==700)
local b=snap(5,600,750,100);local r=M.rates({a,b});assert(#r.devices==1 and r.uploadBytesPerSecond==100 and r.downloadBytesPerSecond==50)
local c=snap(10,1,1,600);r=M.rates({a,b,c});assert(#r.devices==1 and r.devices[1].ip=='172.19.2.22'and r.uploadBytesPerSecond==100)
local d=snap(15,501,251,1100);r=M.rates({a,b,c,d});assert(#r.devices==2 and r.uploadBytesPerSecond==200 and r.downloadBytesPerSecond==150)
-- Counter disappearance/new IP/reset and changed scope must create a new baseline.
r=M.rates({{mono=0,wall=0,hosts={},signature='old'},b});assert(#r.devices==0)
assert(not M.rates({b}).ready)
assert(M.buffer(128*1024,'auto',524288)==524288)
assert(M.buffer(512*1024,'auto',524288)==2097152)
assert(M.buffer(1024*1024,'auto',524288)==4194304)
assert(M.buffer(8*1024*1024,'auto',524288)==16777216)
assert(M.buffer(8*1024*1024,'auto',2097152)==2097152)
assert(not pcall(M.buffer,128*1024,'16777216',524288))
assert(M.buffer(128*1024,'keep',524288)==524288)
print('PASS: dynamic scope/local-address exclusion, aggregation, raw rates, reset/new IP, RAM buffer budgets')

-- Kernel snapshot includes addresses outside netifd (e.g. Tailnet/manual aliases).
local original=io.popen
package.loaded['luci.jsonc']={parse=function()return {{addr_info={{family='inet',['local']='100.65.1.2'},{family='inet',['local']='198.19.255.1'},{family='inet6',['local']='::1'}}}}end}
io.popen=function(command)assert(command:find('/sbin/ip -j -4',1,true));return{read=function()return 'fixture'end,close=function()return true end}end
local addresses=M.local_addresses();assert(#addresses==2 and addresses[1]=='100.65.1.2')
local extra=M.scope({client_network={'100.64.0.0/10','198.19.255.1/32'}},function()end,addresses)
assert(not M.client('100.65.1.2',extra)and not M.client('198.19.255.1',extra)and M.client('100.65.1.3',extra))
io.popen=original
print('PASS: kernel local addresses excluded even outside netifd')
