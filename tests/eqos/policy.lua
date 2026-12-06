local root=arg[1]or'.';package.path=root..'/sources/full/package/custom/prowrt-client-traffic/root/usr/lib/lua/?.lua;'..root..'/sources/full/package/custom/luci-app-eqos/root/usr/lib/lua/?.lua;'..package.path
local M=require 'luci.prowrt_eqos_policy'
local c={sw_interface='clients',upload='40',download='40',limited_network={'10.40.0.0/23','172.19.2.0/24','100.64.0.0/22'},excluded_network={'10.40.0.4/32'}}
local p=M.prepare(c,{{ip='172.19.2.9',upload='25',download='30'}},'br-test',{'10.40.0.1','172.19.2.1'})
local seen,minor={},{};for _,h in ipairs(p.hosts)do assert(not minor[h.minor]);minor[h.minor]=true;seen[h.ip]=h end
assert(seen['10.40.0.255']and seen['10.40.1.0']and seen['172.19.2.2'])
assert(not seen['10.40.0.4']and not seen['10.40.0.1']and not seen['172.19.2.1'])
assert(seen['10.40.0.2'].minor~=seen['172.19.2.2'].minor)
assert(seen['172.19.2.9'].up==25 and seen['172.19.2.9'].down==30)
assert(p.count==1783)
assert(not pcall(M.prepare,{upload='0',download=40,limited_network=c.limited_network},{},'br-test'))
assert(not pcall(M.prepare,{upload=40,download=40,limited_network={'10.0.0.0/8'}},{},'br-test'))
assert(not pcall(M.prepare,c,{{ip='10.99.0.2',upload=40,download=40}},'br-test'))
assert(not pcall(M.prepare,c,{},"br-test;touch /tmp/x"))
local point=M.prepare({upload=1,download=2,limited_network={'192.0.2.0/31','192.0.2.2/32'}},{},'test0');assert(point.count==3)
local b=M.batch(p);assert(b:find('hashkey mask 0x000000ff at 12',1,true)and b:find('at 16',1,true))
assert(b:find('src 10.40.0.4/32 action pass',1,true))
if arg[2]then local f=assert(io.open(arg[2],'w'));f:write(b);f:close()end
print('PASS: 1783 independent addresses, arbitrary ranges, /23 interior addresses, /31 /32, exclusions, overrides, invalid input')
