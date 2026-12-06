;(function(){
 'use strict';
 const keys=new Set(['uploadSpeedStr','downloadSpeedStr']);
 let tracked=[],expires=0;
 function expire(){if(!expires||Date.now()<expires)return;expires=0;for(const row of tracked){row.uploadBytesPerSecond=null;row.downloadBytesPerSecond=null;row.uploadSpeedStr='—';row.downloadSpeedStr='—';}window.prowrtDevices.trafficStatus?.({ready:false});}
 setInterval(expire,1000);
 window.prowrtTraffic={
  track(rows,info){tracked=rows;expires=Date.now()+(info?.ready?Math.max(0,15-(info.cacheAgeSeconds||0))*1000:1);expire();},
  allowed:c=>c?.trafficSortable===true&&keys.has(c.prop),
  value:(r,k)=>{const v=r[k==='uploadSpeedStr'?'uploadBytesPerSecond':'downloadBytesPerSecond'];return Number.isFinite(v)&&v>=0?v:-1;},
  sorted(rows,key,dir){
   if(!keys.has(key))return rows;
   return [...rows].sort((a,b)=>{const av=this.value(a,key),bv=this.value(b,key);if(av<0||bv<0)return (av<0)-(bv<0);return dir*(av-bv)||String(a.ip).localeCompare(String(b.ip),'en',{numeric:true})});
  }
 };
})();
window.prowrtDevices.trafficStatus=function(info){
 if(!location.pathname.replace(/\/$/,'').endsWith('/devicemanagement'))return;
 const table=document.querySelector('#app .custom-table-container');if(!table)return;
 let el=document.getElementById('prowrt-traffic-status');if(!el){el=document.createElement('p');el.id='prowrt-traffic-status';el.style='padding:8px 12px;color:#444';table.before(el);}
 const text=info?.ready?`原生流量统计（nlbwmon）：近 ${Math.round(info.windowSeconds)} 秒平均；合计上传 ${(info.uploadBytesPerSecond*8/1e6).toFixed(1)} Mbps、下载 ${(info.downloadBytesPerSecond*8/1e6).toFixed(1)} Mbps。仅统计选定范围且经过本机的流量，自动排除本机地址。${info.scopeErrors?.length ? " 部分范围未就绪："+info.scopeErrors.join("；") : ""}`:'流量采样尚未就绪、已关闭或已过期，速率显示“—”；可在“网络 → 终端流量统计”配置范围。';
 if(el.textContent!==text)el.textContent=text;
};
