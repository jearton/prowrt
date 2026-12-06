"""Exact known QuickStart asset changes, behind the upstream SHA gate."""
def patch(s):
    def replace(a,b):
        nonlocal s
        assert s.count(a)==1,('Unexpected QuickStart traffic asset',a[:90],s.count(a))
        s=s.replace(a,b)
    # Even an empty list needs one sampling-status read and regular cache refresh.
    replace('yield C(),p.value.length!==0&&d()', 'yield C(),d()')
    for key in ['uploadSpeedStr','downloadSpeedStr']:
        replace('prop:"'+key+'"}', 'prop:"'+key+'",trafficSortable:!0}')
    replace('g=Q(()=>{if(!o.showPagination)return o.data;const C=(o.currentPage-1)*o.pageSize,S=C+o.pageSize;return o.data.slice(C,S)})',
    'trafficKey=E(""),trafficDir=E(-1),trafficRows=Q(()=>window.prowrtTraffic.sorted(o.data,trafficKey.value,trafficDir.value)),sortTraffic=C=>{if(!window.prowrtTraffic.allowed(C))return;trafficDir.value=trafficKey.value===C.prop?-trafficDir.value:-1;trafficKey.value=C.prop;n("update:currentPage",1);n("page-change",1)},trafficMark=C=>trafficKey.value===C.prop?(trafficDir.value<0?" ▼":" ▲"):" ↕",g=Q(()=>{const rows=trafficRows.value;if(!o.showPagination)return rows;const C=(o.currentPage-1)*o.pageSize,S=C+o.pageSize;return rows.slice(C,S)})')
    replace('{selectedRows:l,allSelected:u,isMobile:d,total:c,totalPages:k,paginatedData:g,','{sortTraffic,trafficMark,selectedRows:l,allSelected:u,isMobile:d,total:c,totalPages:k,paginatedData:g,')
    replace('i(l.gettext(c.label)),5)', '[window.prowrtTraffic.allowed(c)?t("button",{type:"button","data-prowrt-traffic-sort":c.prop,onClick:()=>l.sortTraffic(c),style:"border:0;background:none;color:inherit;font:inherit;cursor:pointer",title:"按数值排序；再次点击切换升降序"},i(l.gettext(c.label))+l.trafficMark(c),1):dt(i(l.gettext(c.label)),1)],4)')
    replace('et[rt.ip]={downloadSpeedStr:rt.downloadSpeedStr||"0 B",uploadSpeedStr:rt.uploadSpeedStr||"0 B"}', 'et[rt.ip]={downloadSpeedStr:rt.downloadSpeedStr||"—",uploadSpeedStr:rt.uploadSpeedStr||"—",downloadBytesPerSecond:rt.downloadBytesPerSecond,uploadBytesPerSecond:rt.uploadBytesPerSecond}')
    replace('{downloadSpeedStr:et[rt.ip].downloadSpeedStr,uploadSpeedStr:et[rt.ip].uploadSpeedStr}', '{downloadSpeedStr:et[rt.ip].downloadSpeedStr,uploadSpeedStr:et[rt.ip].uploadSpeedStr,downloadBytesPerSecond:et[rt.ip].downloadBytesPerSecond,uploadBytesPerSecond:et[rt.ip].uploadBytesPerSecond}')
    replace('{downloadSpeedStr:rt.downloadSpeedStr||"0 B",uploadSpeedStr:rt.uploadSpeedStr||"0 B"}', '{downloadSpeedStr:"—",uploadSpeedStr:"—",downloadBytesPerSecond:null,uploadBytesPerSecond:null}')
    replace('P.result&&(m.value=S(P.result,m.value))', 'm.value=S(P.success===0?P.result:[],m.value),window.prowrtTraffic.track(m.value,P.accounting),window.prowrtDevices?.trafficStatus?.(P.accounting)')
    # A hung backend request must not leave the previous samples on screen.
    # The rendered status/error is handled by the shared helper below.
    return s
