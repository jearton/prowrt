// SPDX-License-Identifier: GPL-3.0-or-later
// Render the actual LuCI view in Chrome with an isolated, read-only RPC fixture.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const source = fs.readFileSync(path.join(__dirname, '../sources/full/package/custom/luci-app-tailscale/htdocs/luci-static/resources/view/tailscale/dns.js'), 'utf8');

async function main() {
  const browser = await chromium.launch({ executablePath: process.env.CHROME_EXECUTABLE, headless: true });
  try {
    const page = await browser.newPage();
    await page.route('http://127.0.0.1:19093/**', route => route.fulfill({ contentType: 'text/html', body: '<html><body><main></main></body></html>' }));
    await page.goto('http://127.0.0.1:19093/');
    await page.evaluate(async source => {
      window.calls = [];
      window.statusFixture = { code: 0, backend_state: 'Running', magic_dns_suffix: 'fixture.test', configured_accept_dns: '0', effective_accept_dns: 'false', legacy_adguard_switch: false };
      const rpc = { declare(spec) { return (...args) => {
        calls.push({ method: spec.method, args });
        if (spec.method === 'dns_integration_status') return window.failStatus ? Promise.reject(new Error('status unavailable')) : Promise.resolve(statusFixture);
        return new Promise((resolve, reject) => { window.finishQuery = resolve; window.rejectQuery = reject; });
      }; } };
      const E = (tag, attributes, children) => {
        const node = document.createElement(tag);
        for (const [key, value] of Object.entries(attributes || {})) {
          if (typeof value === 'function') node.addEventListener(key, value);
          else node.setAttribute(key, value);
        }
        for (const child of [children].flat(Infinity)) if (child != null) node.append(child instanceof Node ? child : document.createTextNode(String(child)));
        return node;
      };
      const view = new Function('rpc', 'view', 'E', '_', 'L', source)(rpc, { extend: x => x }, E, x => x, { url: (...parts) => '/cgi-bin/luci/' + parts.join('/') });
      window.dnsView = view;
      document.querySelector('main').append(view.render(await view.load()));
    }, source);
    assert(await page.getByRole('heading', { name: 'DNS Integration', exact: true }).isVisible());
    assert.equal(await page.getByRole('button', { name: /save|apply|reset/i }).count(), 0);
    assert.equal(await page.getByRole('link', { name: 'Open Technitium settings' }).getAttribute('href'), '/cgi-bin/luci/admin/services/technitium');
    const query = page.getByRole('button', { name: 'Test DNS replies' });
    await page.getByLabel('DNS name', { exact: true }).fill('$(touch x).test');
    await page.getByLabel('Expected IPv4 address', { exact: true }).fill('192.0.2.2');
    await query.click();
    assert(await page.getByRole('alert').isVisible());
    assert.equal(await page.evaluate(() => calls.filter(x => x.method === 'dns_integration_query').length), 0);
    await page.getByLabel('DNS name', { exact: true }).fill('HOST.fixture.test');
    await query.click();
    assert(await query.isDisabled());
    await query.dispatchEvent('click');
    assert.equal(await page.evaluate(() => calls.filter(x => x.method === 'dns_integration_query').length), 1);
    assert.deepEqual(await page.evaluate(() => calls.at(-1).args), ['host.fixture.test', '192.0.2.2']);
    await page.evaluate(() => finishQuery({ code: 0, domain: 'host.fixture.test', expected_ipv4: '192.0.2.2', tailnet: { resolver: '100.100.100.100', state: 'expected_address_present', addresses: ['192.0.2.2'] }, local_dns: { resolver: '127.0.0.1', state: 'unexpected_answer', addresses: ['192.0.2.77'] } }));
    await page.getByText('Expected IPv4 address missing', { exact: true }).waitFor();
    assert(await page.getByText('The two query paths have not both returned the expected IPv4 address. Check the conditional zone and Tailscale DNS.', { exact: true }).isVisible());
    await query.click();
    await page.evaluate(() => rejectQuery(new Error('fixture RPC failure')));
    await page.getByRole('alert').waitFor();
    assert.equal(await page.getByRole('alert').innerText(), 'DNS query failed. Check permissions and try again.');
    assert(await query.isEnabled());
    await query.click();
    await page.evaluate(() => finishQuery({ code: 0, domain: 'host.fixture.test', expected_ipv4: '192.0.2.2', tailnet: { resolver: '100.100.100.100', state: 'expected_address_present', addresses: ['192.0.2.2'] }, local_dns: { resolver: '127.0.0.1', state: 'expected_address_present', addresses: ['192.0.2.2', '192.0.2.3'] } }));
    await page.getByText('The expected IPv4 address is present in both replies.', { exact: false }).waitFor();
    assert(await page.getByText('This does not verify forwarding configuration', { exact: false }).isVisible());
    await page.evaluate(() => {
      statusFixture.effective_accept_dns = 'true';
      statusFixture.legacy_adguard_switch = true;
      statusFixture.magic_dns_suffix = '<img src=x onerror=alert(1)>';
    });
    await page.getByRole('button', { name: 'Refresh status' }).click();
    await page.getByText('AdGuard DNS Auto Switch is enabled.', { exact: false }).waitFor();
    assert(await page.getByText('For a router serving local DNS, disable Accept DNS', { exact: false }).isVisible());
    assert.equal(await page.locator('img').count(), 0);
    await page.evaluate(() => { window.failStatus = true; });
    await page.getByRole('button', { name: 'Refresh status' }).click();
    await page.getByText('Unable to read DNS integration status.', { exact: true }).waitFor();
    assert((await page.evaluate(() => calls)).every(x => ['dns_integration_status', 'dns_integration_query'].includes(x.method)));
    console.log(JSON.stringify({ status: 'passed', fixture: 'isolated Chrome RPC fixture', actualHeadscaleTest: false, inputValidation: true, duplicateRequestsBlocked: true, mismatchVisible: true, queryFailureRecovery: true, warningsVisible: true, noConfigurationWrites: true }));
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
