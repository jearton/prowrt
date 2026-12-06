/* Installed native pages in the exact isolated firmware VM; no configuration write. */
const fs=require('fs'),assert=require('assert'),path=require('path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE);
(async()=>{
 const directory=process.argv[2],base='http://192.168.1.1';
 const line=fs.readFileSync(path.join(directory,'http.cookies'),'utf8').split('\n').find(x=>x.split('\t')[5]==='sysauth_http');
 assert(line,'Missing private test session');const fields=line.replace(/^#HttpOnly_/,'').split('\t');
 const browser=await chromium.launch({executablePath:process.env.CHROME_EXECUTABLE||'/usr/bin/google-chrome',headless:true,args:['--no-sandbox']});
 try{
  const context=await browser.newContext({locale:'zh-CN',viewport:{width:1440,height:1000}});
  await context.addCookies([{name:fields[5],value:fields[6],url:base,httpOnly:true}]);
  const page=await context.newPage();
  const unexpectedDialogs=[];
  page.on('dialog',async dialog=>{if(dialog.type()==='beforeunload')await dialog.accept();else {unexpectedDialogs.push(dialog.message());await dialog.dismiss();}});
  await page.goto(base+'/cgi-bin/luci/admin/network/eqos');
  await page.getByText('逐 IP 默认固定上限',{exact:true}).waitFor({timeout:20000});
  const mode=page.locator('.cbi-value').filter({hasText:'逐 IP 默认固定上限'});
  await mode.locator('input[type=checkbox]').check();
  await page.getByText('受限客户端网段',{exact:true}).waitFor();
  assert((await page.locator('body').innerText()).includes('客户端软件接口'));
  await mode.locator('input[type=checkbox]').uncheck();
  await page.goto(base+'/cgi-bin/luci/admin/network/prowrt_traffic');
  await page.getByText('客户端逻辑接口',{exact:true}).waitFor({timeout:20000});
  assert((await page.locator('body').innerText()).includes('统计接收缓冲'));
  await page.goto(base+'/cgi-bin/luci/admin/quickstart');
  await page.getByText(/已发现 \d+ 台设备/).waitFor({timeout:20000});
  assert(!(await page.locator('body').innerText()).includes('家长控制'));
  await page.goto(base+'/cgi-bin/luci/admin/quickstart/devicemanagement');
  // The native full-list API and polling must render the patched table controls.
  const upload=page.locator('button[data-prowrt-traffic-sort=uploadSpeedStr]');
  const download=page.locator('button[data-prowrt-traffic-sort=downloadSpeedStr]');
  try {
   await upload.waitFor({timeout:20000});
   assert.match(await upload.innerText(),/上传|Upload/i);
   assert.match(await download.innerText(),/下载|Download/i);
   await upload.click();await download.click();
   await page.locator('#prowrt-traffic-status').waitFor({timeout:15000});
  } catch(error) {
   console.error(JSON.stringify({url:page.url(),buttons:await page.getByRole('button').allTextContents(),body:(await page.locator('body').innerText()).slice(0,4000)}));
   throw error;
  }
  assert((await page.locator('body').innerText()).includes('原生流量统计') || (await page.locator('body').innerText()).includes('流量采样'));
  const response=await context.request.get(base+'/cgi-bin/luci/admin/network/eqos_status');
  assert(response.ok());const status=await response.json();assert.equal(status.enabled,false);
  assert.deepEqual(unexpectedDialogs,[]);
  console.log(JSON.stringify({status:'passed',installedNativeForms:true,conditionalFields:true,homeCount:true,deviceListSortButtons:true,configurationUnchanged:true}));
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
