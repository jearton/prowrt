module('luci.controller.prowrt_eqos',package.seeall)
function index()
 local n=entry({'admin','network','eqos_status'},call('status'))
 n.leaf=true;n.acl_depends={'luci-app-eqos'}
end
function status()
 local h=require 'luci.http';local u=require 'luci.util'
 local cookie=h.getenv('HTTPS')=='on'and'sysauth_https'or'sysauth_http';local sid=h.getcookie(cookie)or h.getcookie('sysauth')
 local access=sid and u.ubus('session','access',{ubus_rpc_session=sid,scope='uci',object='eqos',['function']='read'})
 h.prepare_content('application/json');h.header('Cache-Control','no-store')
 if not access or access.access~=true then h.status(403,'Forbidden');h.write_json({error='Access denied'});return end
 if h.getenv('REQUEST_METHOD')~='GET'then h.status(405,'Method Not Allowed');h.write_json({error='GET required'});return end
 h.write_json(require('luci.prowrt_eqos_status').get())
end
