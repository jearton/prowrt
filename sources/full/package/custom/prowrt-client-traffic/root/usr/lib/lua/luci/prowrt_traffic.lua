-- SPDX-License-Identifier: MIT
-- One cumulative source for list rates and totals; never scans conntrack/Mihomo.
local M={};local ip=require 'luci.prowrt_ipv4'
local array=function(v)return setmetatable(v or {},{__jsontype='array'})end
function M.local_addresses()
 local pipe=assert(io.popen('/usr/bin/timeout 2 /sbin/ip -j -4 address show 2>/dev/null'),'Unable to read local IPv4 addresses')
 local body=pipe:read(1048577);local ok=pipe:close()
 local rows=ok and body and #body<=1048576 and require('luci.jsonc').parse(body)
 assert(type(rows)=='table','Local IPv4 address snapshot unavailable')
 local addresses={}
 for _,device in ipairs(rows)do for _,a in ipairs(device.addr_info or {})do
  if a.family=='inet'and ip.number(a['local'])then addresses[#addresses+1]=a['local']end
 end end
 assert(#addresses>0,'No local IPv4 addresses available')
 return addresses
end
function M.scope(c,status,local_addresses)
 local scope={nets=ip.nets(c.client_network),excluded=ip.nets(c.excluded_network),localIPs={},errors={}}
 local names=ip.list(c.interface);assert(#names<=16,'At most 16 interfaces')
 for _,name in ipairs(names) do
  assert(name:match('^[%w_%-]+$'),'Invalid logical interface')
  local s=status(name)
  if not s or s.up~=true then scope.errors[#scope.errors+1]='Interface unavailable: '..name
  else
   for _,a in ipairs(s['ipv4-address'] or {}) do
    local n=ip.number(a.address)
    if n then scope.nets[#scope.nets+1]=ip.cidr(a.address..'/'..a.mask);scope.localIPs[a.address]=true end
   end
  end
 end
 for _,address in ipairs(local_addresses or {}) do scope.localIPs[address]=true end
 assert(#scope.nets<=64,'Too many resolved networks')
 scope.signature='';local keys={}
 for _,n in ipairs(scope.nets)do keys[#keys+1]='+'..n.text end
 for _,n in ipairs(scope.excluded)do keys[#keys+1]='-'..n.text end
 for address in pairs(scope.localIPs)do keys[#keys+1]='!'..address end
 table.sort(keys);scope.signature=table.concat(keys,';')
 return scope
end
function M.client(address,scope)
 local n=ip.number(address);if not n or scope.localIPs[address] then return false end
 for _,net in ipairs(scope.excluded) do if ip.contains(net,n) then return false end end
 for _,net in ipairs(scope.nets) do if ip.contains(net,n) then return true end end
 return false
end
function M.snapshot(doc,mono,wall,scope)
 assert(type(doc)=='table' and type(doc.columns)=='table' and type(doc.data)=='table','Invalid nlbw JSON')
 assert(type(mono)=='number' and mono>=0,'Invalid monotonic clock')
 local col={};for i,k in ipairs(doc.columns) do col[k]=i end
 assert(col.ip and col.tx_bytes and col.rx_bytes,'Missing nlbw counters')
 local hosts={};local count=0
 for _,r in ipairs(doc.data) do
  local address=r[col.ip]
  if M.client(address,scope) then
   local up,down=tonumber(r[col.tx_bytes]),tonumber(r[col.rx_bytes])
   assert(up and down and up>=0 and down>=0 and up<2^53 and down<2^53,'Invalid byte counter')
   if not hosts[address] then count=count+1;hosts[address]={up=0,down=0} end
   assert(count<=8192,'Too many accounting hosts')
   hosts[address].up=hosts[address].up+up;hosts[address].down=hosts[address].down+down
  end
 end
 return {mono=mono,wall=wall,hosts=hosts,signature=scope.signature,scopeErrors=scope.errors}
end
function M.rates(history)
 local last=history[#history];if not last then return end
 local first=history[1];local dt=last.mono-first.mono
 local result={ready=dt>=4,generatedAt=last.wall,generatedMono=last.mono,source='nlbwmon',windowSeconds=dt,devices=array(),scopeErrors=array(last.scopeErrors)}
 if dt<4 then return result end
 local up,down=0,0
 for address,c in pairs(last.hosts) do
  local base,previous
  for _,s in ipairs(history) do
   local v=s.hosts[address]
   if s.signature~=last.signature or not v then base=nil;previous=nil
   else
    if not previous or v.up<previous.up or v.down<previous.down then base=s end
    previous=v
   end
  end
  local p=base and base.hosts[address];local span=base and last.mono-base.mono or 0
  if p and span>=4 then
   local u=(c.up-p.up)/span;local d=(c.down-p.down)/span
   result.devices[#result.devices+1]={ip=address,uploadBytesPerSecond=u,downloadBytesPerSecond=d,windowSeconds=span}
   up=up+u;down=down+d
  end
 end
 table.sort(result.devices,function(a,b)return ip.number(a.ip)<ip.number(b.ip)end)
 result.uploadBytesPerSecond=up;result.downloadBytesPerSecond=down
 return result
end
function M.load()
 local fs=require 'nixio.fs';local json=require 'luci.jsonc';local c=require('luci.model.uci').cursor()
 if c:get('prowrt_traffic','main','enabled')~='1' then return end
 local path='/tmp/prowrt-traffic/rates.json';local st=fs.stat(path)
 local v=st and st.size<=2097152 and json.parse(fs.readfile(path) or '')
 local now=tonumber((fs.readfile('/proc/uptime') or ''):match('^([%d.]+)'))
 if type(v)~='table' or not v.ready or not now or type(v.generatedMono)~='number' or now<v.generatedMono or now-v.generatedMono>15 then return end
 v.cacheAgeSeconds=now-v.generatedMono
 return v
end
local function format(v)
 local units={'B/s','KiB/s','MiB/s','GiB/s'};local i=1
 while v>=1024 and i<#units do v=v/1024;i=i+1 end
 return string.format('%.2f %s',v,units[i])
end
function M.response()
 local v=M.load()
 if not v then return {success=-1000,error='Native traffic sampling unavailable or expired',result=array(),accounting={ready=false,source='nlbwmon'}} end
 for _,r in ipairs(v.devices) do r.uploadSpeedStr=format(r.uploadBytesPerSecond);r.downloadSpeedStr=format(r.downloadBytesPerSecond) end
 local rows=v.devices;v.devices=nil;return {success=0,result=rows,accounting=v}
end
function M.merge(value)
 if type(value)~='table' or value.success~=0 or type(value.result)~='table' then return value end
 local cache=M.load();if not cache then return value end
 local rows=value.result.devices or array();local seen={};for _,r in ipairs(rows)do seen[r.ip]=true end
 for _,r in ipairs(cache.devices)do
  if not seen[r.ip] and (r.uploadBytesPerSecond>0 or r.downloadBytesPerSecond>0) then
   rows[#rows+1]={ip=r.ip,mac='',hostname='',intr='native-accounting',prowrtReadOnly=true,uploadSpeedStr='—',downloadSpeedStr='—',accountingSource='nlbwmon',speedLimit={ip=r.ip,mac='',networkAccess=true},staticAssigned={assignedIP=r.ip,assignedMac=''}}
   seen[r.ip]=true
  end
 end
 value.result.devices=rows;value.result.prowrtReadOnly=true
 return value
end
function M.buffer(memoryKiB,profile,configured)
 local mib=1024*1024;local memory=memoryKiB*1024
 configured=tonumber(configured) or 524288
 if profile=='keep' then return configured end
 local target
 if profile=='auto' or not profile then
  target=memory>=4*1024*mib and 16*mib or memory>=1024*mib and 4*mib or memory>=512*mib and 2*mib or 524288
  -- Respect an administrator's non-default nlbwmon value; keep is available explicitly.
  if configured~=524288 then target=configured end
 else target=tonumber(profile);assert(target and target>=262144 and target%1==0,'Invalid buffer setting') end
 assert(target<=math.max(524288,math.floor(memory/32)),'Receive buffer exceeds memory budget (1/32 RAM)')
 return target
end
return M
