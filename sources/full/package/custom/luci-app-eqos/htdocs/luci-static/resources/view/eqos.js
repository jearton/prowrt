'use strict';
'require form';
'require network';
'require uci';
'require view';
'require tools.widgets as widgets';

return view.extend({
	load() {
		return Promise.all([
			uci.load('eqos'),
			network.getHostHints(),
			network.getDevices(),
            fetch(L.url('admin/network/eqos_status'), {credentials:'same-origin',cache:'no-store'}).then(r=>{if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}).catch(()=>({error:'运行状态读取失败'}))
		]);
	},

	render(data) {
		let m, s, o;
		const hosts = data[1]?.hosts || {};
		const devices = (data[2] || []).filter((dev) => /^eth[0-9]+(?:\.[0-9]+)?$/.test(dev.getName()));

		m = new form.Map('eqos', _('EQoS'),
			'可使用原有手工规则，或为选定网段每个 IPv4 地址设置独立固定上限。默认关闭；不是共享上限或最低带宽保证。');

		s = m.section(form.TypedSection, 'eqos');
		s.anonymous = true;
		s.addremove = false;

		o = s.option(form.Flag, 'enabled', _('Enable'));
		o.default = o.disabled;
		o.rmempty = false;

		o = s.option(form.ListValue, 'mode', _('QoS mode'),
			_('Software mode keeps per-IP limits. Qualcomm NSS mode uses nssifb hardware shaping for total bandwidth only.'));
		o.value('software', _('Software QoS (per-IP)'));
		o.value('nss', _('Qualcomm NSS hardware QoS'));
		o.default = 'software';
		o.rmempty = false;

        o = s.option(form.Flag, 'per_ip_default', '逐 IP 默认固定上限');
        o.depends('mode','software');o.rmempty=false;o.default='0';
        o = s.option(widgets.NetworkSelect, 'sw_interface', '客户端软件接口', '选择客户端流量经过的逻辑接口，运行时解析实际设备。该设备不能同时由 SQM/EQoS Plus 等管理队列。');
        o.depends({mode:'software',per_ip_default:'1'});o.nocreate=true;o.rmempty=false;o.default='lan';
        o = s.option(form.DynamicList, 'limited_network', '受限客户端网段', '每个有效 IPv4 地址预置独立上限，不依赖 ARP/DHCP/SNMP。最多 8192 个地址；/31、/32 的地址均可使用。');
        o.depends({mode:'software',per_ip_default:'1'});o.datatype='cidr4';
        o = s.option(form.DynamicList, 'excluded_network', '不限速网段');
        o.depends({mode:'software',per_ip_default:'1'});o.datatype='cidr4';
        o = s.option(form.Flag, 'bypass_private', '私有地址对端通信旁路');
        o.depends({mode:'software',per_ip_default:'1'});o.default='1';o.rmempty=false;
        o = s.option(form.DummyValue, '_runtime', '当前生效状态（刷新后核对）');
        o.cfgvalue=()=>{const r=data[3]||{};return r.error || (r.active ? `设备 ${r.interface}，每 IP 默认上传 ${r.upload} / 下载 ${r.download} Mbps，${r.hostCount} 个地址；当前保存 ${r.savedUpload}/${r.savedDownload} Mbps。` : '逐 IP 默认策略未生效；原有手工模式请核对服务状态。');};

		o = s.option(form.Value, 'download', _('Download speed (Mbit/s)'),
			'手工模式为总带宽；逐 IP 默认模式为每个 IP 的下载固定上限（Mbps）。');
		o.datatype = 'and(uinteger,range(1,10000))';
		o.rmempty = false;

		o = s.option(form.Value, 'upload', _('Upload speed (Mbit/s)'),
			'手工模式为总带宽；逐 IP 默认模式为每个 IP 的上传固定上限（Mbps）。');
		o.datatype = 'and(uinteger,range(1,10000))';
		o.rmempty = false;

		o = s.option(form.ListValue, 'nss_interface', _('NSS physical interface'),
			_('Physical interface used by nssifb, usually the WAN Ethernet device.'));
		for (const dev of devices)
			o.value(dev.getName(), dev.getName());
		o.placeholder = 'eth0';
		o.depends('mode', 'nss');

		o = s.option(form.Value, 'nss_qdisc_opts', _('NSS advanced options'),
			_('Optional nssfq_codel options, for example "interval 50ms quantum 304".'));
		o.depends('mode', 'nss');

		o = s.option(form.DummyValue, '_nss_note', _('NSS mode notes'));
		o.depends('mode', 'nss');
		o.cfgvalue = function() {
			return _('Qualcomm NSS mode only shapes total upload/download bandwidth on the selected physical interface. Per-IP device rules below are ignored in this mode.');
		};

		s = m.section(form.TableSection, 'device', _('Speed limit based on IP address'),
			'软件手工模式沿用原有规则；逐 IP 默认模式中用于覆盖选定网段内个别 IP 的上限。范围外规则会拒绝应用，保留原运行策略。');
		s.addremove = true;
		s.anonymous = true;
		s.sortable = true;

		o = s.option(form.Flag, 'enabled', _('Enable'));
		o.default = o.enabled;

		o = s.option(form.Value, 'ip', _('IP address'));
		o.datatype = 'ip4addr';
		for (const i of Object.entries(hosts))
			for (const ip_addr of (i[1].ipaddrs || []))
				if (ip_addr) {
					const ip_host = i[1].name;
					o.value(ip_addr, ip_host ? String.format('%s (%s)', ip_host, ip_addr) : ip_addr)
				}
		o.rmempty = false;

		o = s.option(form.Value, 'download', _('Download speed (Mbit/s)'));
		o.datatype = 'and(uinteger,range(1,10000))';
		o.rmempty = false;

		o = s.option(form.Value, 'upload', _('Upload speed (Mbit/s)'));
		o.datatype = 'and(uinteger,range(1,10000))';
		o.rmempty = false;

		o = s.option(form.Value, 'comment', _('Comment'));

		return m.render();
	}
});
