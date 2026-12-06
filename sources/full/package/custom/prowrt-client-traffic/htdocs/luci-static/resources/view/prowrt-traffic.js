'use strict';
'require view';
'require form';
'require tools.widgets as widgets';
return view.extend({
 render() {
  let m=new form.Map('prowrt_traffic','终端流量统计','设备列表速率与合计统一来自 nlbwmon 累计字节，约 30 秒滑动平均。仅统计经过本机且被 nlbwmon 记录的流量，计量范围遵循“带宽监控”的本地网络设置；不是接口总流量或运营商计费量。');
  let s=m.section(form.NamedSection,'main','traffic'),o;
  o=s.option(form.Flag,'enabled','启用同源速率采样');o.rmempty=false;
  o=s.option(widgets.NetworkSelect,'interface','客户端逻辑接口','自动使用接口 IPv4 网段；跨三层终端还需加入下面的客户端网段。');o.multiple=true;o.nocreate=true;o.optional=true;
  o=s.option(form.DynamicList,'client_network','额外客户端网段');o.datatype='cidr4';
  o=s.option(form.DynamicList,'excluded_network','排除网段','始终排除本机全部 IPv4 地址（含动态接口及手工地址），避免把代理出口与终端重复相加。');o.datatype='cidr4';
  o=s.option(form.ListValue,'buffer_profile','统计接收缓冲','自动档按内存选择 512 KiB、2、4 或 16 MiB，保留 nlbwmon 已设的非默认缓冲；超过 RAM 1/32 的新值拒绝。应用时重载统计服务，不影响业务转发。');
  for(const [v,label] of [['auto','自动（按内存）'],['keep','保留 nlbwmon 值'],['524288','512 KiB'],['2097152','2 MiB'],['4194304','4 MiB'],['16777216','16 MiB']])o.value(v,label);
  o.default='auto';o.rmempty=false;
  o=s.option(form.DummyValue,'_scope','计量说明');o.cfgvalue=()=> '不依赖 Mihomo 或 SNMP 成功采集。新 IP、计数回退、统计周期切换和范围变更重新建立基线；超过 15 秒未更新显示“—”。采样启用时 nlbwmon 每 5 秒刷新；停止时恢复其原配置间隔。';
  return m.render();
 }
});
