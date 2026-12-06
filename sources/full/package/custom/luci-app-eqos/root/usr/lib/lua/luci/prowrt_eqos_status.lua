local M={}
function M.get()
 local fs=require 'nixio.fs';local json=require 'luci.jsonc';local u=require('luci.model.uci').cursor();local ip=require 'luci.prowrt_ipv4'
 local c;u:foreach('eqos','eqos',function(row)if not c then c=row end end);c=c or {}
 local r=json.parse(fs.readfile('/var/run/prowrt-eqos/status.json')or'')or{}
 r.active=false
 if fs.access('/var/run/prowrt-eqos/owned') and ip.device(r.interface) then
  local pipe=io.popen("/sbin/tc qdisc show dev '"..r.interface.."' 2>/dev/null");local body=pipe and pipe:read('*a')or'';if pipe then pipe:close()end
  local p=io.popen('/sbin/tc qdisc show dev prowrt-eqos-up 2>/dev/null');local b=p and p:read('*a')or'';if p then p:close()end
  r.active=body:find('qdisc htb 7e01: root',1,true)~=nil and b:find('qdisc htb 7e02: root',1,true)~=nil
 end
 r.enabled=c.enabled=='1';r.perIpDefault=c.per_ip_default=='1'
 r.savedUpload=tonumber(c.upload);r.savedDownload=tonumber(c.download);r.savedInterface=c.sw_interface or 'lan'
 r.savedNetworks=c.limited_network or {};r.savedExcluded=c.excluded_network or {}
 return r
end
return M
