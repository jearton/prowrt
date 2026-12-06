-- SPDX-License-Identifier: MIT
local M={}
function M.number(s)
 if type(s)~='string' then return end
 local a,b,c,d=s:match('^(%d+)%.(%d+)%.(%d+)%.(%d+)$')
 if not a then return end
 a,b,c,d=tonumber(a),tonumber(b),tonumber(c),tonumber(d)
 if a>255 or b>255 or c>255 or d>255 then return end
 return a*16777216+b*65536+c*256+d
end
function M.ip(n) return string.format('%d.%d.%d.%d',math.floor(n/16777216)%256,math.floor(n/65536)%256,math.floor(n/256)%256,n%256) end
function M.cidr(s)
 assert(type(s)=='string','Expected IPv4 CIDR')
 local addr,mask=s:match('^([^/]+)/(%d+)$');local n=M.number(addr);mask=tonumber(mask)
 assert(n and mask and mask>=0 and mask<=32,'Invalid IPv4 CIDR: '..s)
 local size=2^(32-mask);local base=math.floor(n/size)*size
 return {base=base,last=base+size-1,size=size,prefix=mask,text=M.ip(base)..'/'..mask}
end
function M.contains(net,n) return n>=net.base and n<=net.last end
function M.list(v)
 if type(v)=='table' then return v end
 local result={};for item in tostring(v or ''):gmatch('%S+') do result[#result+1]=item end;return result
end
function M.nets(v)
 local result={};for _,s in ipairs(M.list(v)) do result[#result+1]=M.cidr(s);assert(#result<=32,'At most 32 networks') end;return result
end
function M.device(s) return type(s)=='string' and #s<=15 and s:match('^[%w_][%w_.:%-]*$')~=nil end
return M
