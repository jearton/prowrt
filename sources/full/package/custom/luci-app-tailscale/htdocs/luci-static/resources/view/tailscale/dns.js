/* SPDX-License-Identifier: GPL-3.0-only */
'use strict';
'require rpc';
'require view';

const callDnsStatus = rpc.declare({
	object: 'luci.tailscale', method: 'dns_integration_status', expect: { '': {} }, reject: true
});
const callDnsQuery = rpc.declare({
	object: 'luci.tailscale', method: 'dns_integration_query',
	params: ['domain', 'expected_ipv4'], expect: { '': {} }, reject: true
});

function validDomain(value) {
	return value.length <= 253 && value.split('.').length >= 2 &&
		value.split('.').every(label => /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/i.test(label)) &&
		!/^\d+$/.test(value.split('.').pop());
}

function validIpv4(value) {
	return value.split('.').length === 4 && value.split('.').every(part =>
		/^(?:0|[1-9]\d{0,2})$/.test(part) && Number(part) <= 255);
}

function renderDnsStatus(status) {
	if (!status || status.code !== 0)
		return E('p', { role: 'alert' }, _('Unable to read DNS integration status.'));
	const acceptance = { 'true': _('Enabled'), 'false': _('Disabled'), unknown: _('Unknown') };
	const configured = status.configured_accept_dns === '0' ? _('Disabled') : _('Enabled');
	const rows = [
		[_('Tailscale state'), status.backend_state || _('Unknown')],
		[_('MagicDNS suffix'), status.magic_dns_suffix || _('Not available')],
		[_('Accept DNS (saved configuration)'), configured],
		[_('Accept DNS (running daemon)'), acceptance[status.effective_accept_dns] || _('Unknown')]
	];
	const content = [E('table', { class: 'table' }, rows.map(row => E('tr', {}, [
		E('th', { class: 'th' }, row[0]), E('td', { class: 'td' }, row[1])
	])))];
	if (status.effective_accept_dns === 'true' || status.configured_accept_dns !== '0')
		content.push(E('p', { class: 'alert-message warning' },
			_('For a router serving local DNS, disable Accept DNS in Global Settings after checking bootstrap resolution. Saved and running values can differ. This page never changes either value.')));
	if (status.legacy_adguard_switch)
		content.push(E('p', { class: 'alert-message warning' },
			_('AdGuard DNS Auto Switch is enabled. It manages AdGuard upstreams only. Disable it when migrating to Technitium, after reviewing the existing profile.')));
	return E('div', {}, content);
}

function renderDnsQuery(result) {
	if (!result || result.code !== 0 || !result.tailnet || !result.local_dns)
		return E('p', { role: 'alert' }, _('DNS query failed. Check permissions and try again.'));
	const states = {
		expected_address_present: _('Expected IPv4 address present'),
		unexpected_answer: _('Expected IPv4 address missing'),
		query_failed: _('Query failed or timed out'),
		answer_limit: _('Too many answers; result is incomplete')
	};
	const matched = result.tailnet.state === 'expected_address_present' && result.local_dns.state === 'expected_address_present';
	return E('div', {}, [
		E('p', {}, result.domain + ' / A / ' + result.expected_ipv4),
		E('table', { class: 'table' }, [
			E('tr', {}, [_('Resolver'), _('Result'), _('IPv4 answers')].map(text => E('th', { class: 'th' }, text))),
			...[result.tailnet, result.local_dns].map(item => E('tr', {}, [
				E('td', { class: 'td' }, item.resolver),
				E('td', { class: 'td' }, states[item.state] || _('Unknown')),
				E('td', { class: 'td' }, (item.addresses || []).join(', ') || '—')
			]))
		]),
		E('p', { role: 'status' }, matched
			? _('The expected IPv4 address is present in both replies. This does not verify forwarding configuration, cache misses, other names or other record types.')
			: _('The two query paths have not both returned the expected IPv4 address. Check the conditional zone and Tailscale DNS.'))
	]);
}

return view.extend({
	load() {
		return callDnsStatus().catch(() => null);
	},
	render(status) {
		const statusBox = E('div', { id: 'dns-integration-status' }, renderDnsStatus(status));
		const resultBox = E('div', { id: 'dns-query-result', 'aria-live': 'polite' });
		const domain = E('input', { id: 'dns-query-domain', class: 'cbi-input-text', type: 'text', maxlength: 253, autocomplete: 'off' });
		const expected = E('input', { id: 'dns-query-expected', class: 'cbi-input-text', type: 'text', maxlength: 15, autocomplete: 'off' });
		let queryInFlight = false, statusInFlight = false;
		const refresh = E('button', { type: 'button', class: 'cbi-button cbi-button-action', click: async function() {
			if (statusInFlight) return;
			statusInFlight = true; refresh.disabled = true;
			try { statusBox.replaceChildren(renderDnsStatus(await callDnsStatus())); }
			catch (error) { statusBox.replaceChildren(renderDnsStatus(null)); }
			finally { statusInFlight = false; refresh.disabled = false; }
		} }, _('Refresh status'));
		const queryButton = E('button', { type: 'button', class: 'cbi-button cbi-button-action', click: async function() {
			if (queryInFlight) return;
			const name = domain.value.trim().toLowerCase(), ip = expected.value.trim();
			if (!validDomain(name) || !validIpv4(ip)) {
				resultBox.replaceChildren(E('p', { role: 'alert' }, _('Enter a full DNS name and one expected IPv4 address. Use ASCII or punycode labels.')));
				return;
			}
			queryInFlight = true; queryButton.disabled = true; domain.disabled = true; expected.disabled = true;
			resultBox.replaceChildren(E('p', { role: 'status' }, _('Querying local DNS and Tailnet DNS…')));
			try { resultBox.replaceChildren(renderDnsQuery(await callDnsQuery(name, ip))); }
			catch (error) { resultBox.replaceChildren(renderDnsQuery(null)); }
			finally { queryInFlight = false; queryButton.disabled = false; domain.disabled = false; expected.disabled = false; }
		} }, _('Test DNS replies'));
		return E('div', { class: 'cbi-map' }, [
			E('h2', {}, _('DNS Integration')),
			E('p', {}, _('Use Technitium as the client DNS entry point. Configure persistent conditional zones in its native console; this page only reads status and sends on-demand A queries.')),
			E('ol', {}, [
				E('li', {}, _('Keep local authoritative records in Technitium. Forward only the MagicDNS suffix and explicitly selected Headscale names to 100.100.100.100 using a Conditional Forwarder zone and UDP.')),
				E('li', {}, _('Keep public queries on the existing OpenClash/Mihomo path when linkage is enabled. Tailscale must not replace Technitium global forwarders.')),
				E('li', {}, _('Keep conditional zones when Tailscale is unavailable. Uncached internal queries may fail; do not redirect them to public DNS.')),
				E('li', {}, _('Verify control-server and proxy-node names before connecting. Avoid forwarding a domain to Tailscale when Tailscale forwards that same domain back to Technitium. Test unknown and public names before forwarding a mixed public/private domain.')),
				E('li', {}, _('Keep Protect Tailscale Traffic enabled when using OpenClash. Client DNS interception and DNS listener access remain firewall settings.'))
			]),
			E('p', {}, [
				E('a', { href: L.url('admin', 'services', 'technitium') }, _('Open Technitium settings')), ' · ',
				E('a', { href: L.url('admin', 'services', 'tailscale', 'setting') }, _('Global Settings'))
			]),
			E('p', {}, _('Existing AdGuard integration remains in Global Settings → AdGuard DNS. No DNS service, API token, conditional zone or upstream is changed by visiting this page.')),
			statusBox, refresh,
			E('h3', {}, _('Compare DNS replies')),
			E('p', {}, _('Enter a known internal host and its expected IPv4 address. The fixed targets are this router’s 127.0.0.1:53 and its local Tailscale 100.100.100.100:53. Queries can populate DNS caches.')),
			E('p', {}, [E('label', { for: 'dns-query-domain' }, _('DNS name')), ' ', domain]),
			E('p', {}, [E('label', { for: 'dns-query-expected' }, _('Expected IPv4 address')), ' ', expected]),
			queryButton, resultBox
		]);
	},
	handleSave: null,
	handleSaveApply: null,
	handleReset: null
});
