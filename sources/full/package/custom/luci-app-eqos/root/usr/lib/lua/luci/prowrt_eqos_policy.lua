-- SPDX-License-Identifier: MIT
-- Independent per-address ceilings; bounded generation with /24 hash buckets.
local M={};local ip=require 'luci.prowrt_ipv4';M.ip=ip.ip;M.number=ip.number
local private=ip.nets({'10.0.0.0/8','172.16.0.0/12','192.168.0.0/16'})
local function rate(v)v=tonumber(v);assert(v and v%1==0 and v>=1 and v<=10000,'Rate must be an integer 1..10000 Mbps');return v end
function M.prepare(c,overrides,device,local_addresses)
 assert(ip.device(device),'Invalid or unavailable software device')
 local nets=ip.nets(c.limited_network);assert(#nets>0,'Select at least one client network')
 local excluded=ip.nets(c.excluded_network);local localIPs={};for _,a in ipairs(local_addresses or {})do localIPs[a]=true end
 local up,down=rate(c.upload),rate(c.download);local hosts={};local count=0
 for _,net in ipairs(nets) do
  assert(net.size<=16384,'Subnet too large; maximum /18')
  local first,last=net.base,net.last;if net.prefix<=30 then first=first+1;last=last-1 end
  for n=first,last do
   local address=ip.ip(n);local skip=localIPs[address] or n==0 or n>=3758096384 or math.floor(n/16777216)==127
   for _,e in ipairs(excluded)do if ip.contains(e,n)then skip=true;break end end
   if not skip and not hosts[address]then count=count+1;assert(count<=8192,'At most 8192 shaped IPv4 addresses');hosts[address]={ip=address,n=n,up=up,down=down}end
  end
 end
 assert(count>0,'No eligible client addresses')
 for _,r in ipairs(overrides or {})do
  if r.enabled~='0'then
   assert(hosts[r.ip],'Individual rule must be within eligible client scope')
   hosts[r.ip].up=rate(r.upload);hosts[r.ip].down=rate(r.download)
  end
 end
 local list={};for _,h in pairs(hosts)do list[#list+1]=h end;table.sort(list,function(a,b)return a.n<b.n end)
 local groups,seen={},{}
 for i,h in ipairs(list)do
  local base=math.floor(h.n/256)*256
  if not seen[base]then
   local id=100+#groups;assert(id<2048,'Too many hash groups')
   seen[base]=string.format('%x',id);groups[#groups+1]={network=ip.ip(base)..'/24',table=seen[base]}
  end
  h.minor=string.format('%x',i+255);h.bucket=string.format('%x',h.n%256);h.table=seen[base]
 end
 return {interface=device,ifb='prowrt-eqos-up',upload=up,download=down,hosts=list,groups=groups,networks=nets,excluded=excluded,count=count,bypassPrivate=c.bypass_private~='0',logicalInterface=c.sw_interface}
end
function M.batch(p)
 local out={};local function add(s)out[#out+1]=s end
 add('qdisc add dev '..p.interface..' root handle 7e01: htb default 0')
 add('qdisc add dev '..p.ifb..' root handle 7e02: htb default 0')
 for _,entry in ipairs({{p.interface,'dst',16,'down','7e01'},{p.ifb,'src',12,'up','7e02'}})do
  local dev,field,offset,direction,major=unpack(entry)
  if direction=='down' and p.bypassPrivate then for _,net in ipairs(private)do add('filter add dev '..dev..' parent '..major..': protocol ip pref 1 u32 match ip src '..net.text..' flowid '..major..':0')end end
  for _,g in ipairs(p.groups)do add('filter add dev '..dev..' parent '..major..': protocol ip pref 10 handle '..g.table..': u32 divisor 256')end
  for _,h in ipairs(p.hosts)do
   add(string.format('class add dev %s parent %s: classid %s:%s htb rate %dmbit ceil %dmbit burst 64kb cburst 64kb quantum 15140',dev,major,major,h.minor,h[direction],h[direction]))
   add(string.format('qdisc add dev %s parent %s:%s pfifo limit 128',dev,major,h.minor))
   add(string.format('filter add dev %s parent %s: protocol ip pref 10 u32 ht %s:%s: match ip %s %s/32 flowid %s:%s',dev,major,h.table,h.bucket,field,h.ip,major,h.minor))
  end
  for _,g in ipairs(p.groups)do add(string.format('filter add dev %s parent %s: protocol ip pref 10 u32 match ip %s %s hashkey mask 0x000000ff at %d link %s:',dev,major,field,g.network,offset,g.table))end
 end
 add('qdisc add dev '..p.interface..' handle ffff: ingress')
 if p.bypassPrivate then for _,net in ipairs(private)do add('filter add dev '..p.interface..' parent ffff: protocol ip pref 1 u32 match ip dst '..net.text..' action pass')end end
 -- Excluded and local addresses must bypass even if they overlap included scopes.
 for _,net in ipairs(p.excluded)do add('filter add dev '..p.interface..' parent ffff: protocol ip pref 2 u32 match ip src '..net.text..' action pass')end
 for _,net in ipairs(p.networks)do add('filter add dev '..p.interface..' parent ffff: protocol ip pref 10 u32 match ip src '..net.text..' action mirred egress redirect dev '..p.ifb)end
 return table.concat(out,'\n')..'\n'
end
return M
