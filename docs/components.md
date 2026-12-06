# 额外组件与菜单

下表只列定制方案涉及的组件。已安装版本以该次镜像 manifest 为准，第三方精确提交及哈希见 [来源锁](../custom-sources.lock.json)。

| LuCI 菜单 | 组件 | 说明 |
| --- | --- | --- |
| 登录页、系统 → Argon 主题设置 | [Argon 3.1.4](https://github.com/jerrykuku/luci-theme-argon) | 主题、壁纸和中文设置 |
| 首页、网络向导 | [iStoreOS Quickstart](https://github.com/istoreos/quickstart)、[iStore](https://github.com/linkease/istore) | 首页、网络向导和应用入口；隐藏存储、下载和远程穿透卡片 |
| 系统 → 实时监控 | [Netdata 2.13.0](https://github.com/netdata/netdata)、LuCI 入口 | 预置本地概览、逐接口流量和主机指标 |
| 系统 → 终端 | [ttyd](https://github.com/tsl0922/ttyd) | 校验 LuCI 写权限后仍需输入系统用户名和密码；终端高度自适应 |
| 系统 → 文件管理、文件传输、磁盘管理、分区扩容 | LuCI File Manager、FileTransfer、[DiskMan](https://github.com/sbwml/luci-app-diskman)、[PartExp](https://github.com/sirpdboy/luci-app-partexp) | 本机系统维护 |
| 系统 → 定时重启、关机、自定义命令 | Autoreboot、PoweroffDevice、LuCI Commands | 管理操作 |
| 服务 → Technitium DNS | [Technitium 15.6.2](https://github.com/TechnitiumSoftware/DnsServer) · [控制台 1.4.2](https://github.com/byGarcia/technitium-console) · [LuCI 插件](https://github.com/jearton/luci-app-technitium) | 主 DNS、域名区域、广告过滤和查询统计 |
| 服务 → AdGuard Home | [AdGuard Home 0.107.79](https://github.com/AdguardTeam/AdGuardHome) | 可选 DNS 过滤，随镜像提供，默认停用 |
| 服务 → OpenClash | [OpenClash 0.48.002-r3](https://github.com/vernesong/OpenClash)、[Mihomo 1.19.34](https://github.com/MetaCubeX/mihomo)、[Zashboard 3.30.0](https://github.com/Zephyruso/zashboard)、[MetaCubeXD 1.276.0](https://github.com/MetaCubeX/metacubexd) | 基于规则的代理分流；面板独立锁定；r3 增加可选 DNS 分流／主 DNS 联动及大 YAML 表单修复，见[维护说明](openclash-dns-integration-20261124.md) |
| 服务 → DDNS-GO | [DDNS-GO 6.17.8](https://github.com/jeessy2/ddns-go) | 动态 DNS |
| 服务 → Tailscale；网络 → 接口（WireGuard） | [LuCI Tailscale 1.2.17](https://github.com/jearton/luci-app-tailscale)、[Tailscale 1.104.7](https://github.com/tailscale/tailscale)、WireGuard | 远程接入和隧道；`25.12.6-20261130.1` 起合并菜单，见[调整说明](tailscale-services-menu-20261130.md) |
| 服务 → 应用过滤 | [OpenAppFilter](https://github.com/destan19/OpenAppFilter) | 应用识别与过滤 |
| 网络 → 负载均衡、网速控制、SQM 队列管理 | [nftables mwan3](https://github.com/dl12345/mwan3)、EQoS/EQoS Plus、SQM | 多 WAN 策略、限速和队列管理 |
| 服务 → 带宽监控；网络 → 网速测试、IP/MAC 绑定 | nlbwmon、vnStat2、iperf3/LibreSpeed、Arpbind | 计量、测速和静态邻居 |
| 网络 → 终端流量统计 | ProWrt 共享 nlbwmon 采样 | 默认 LAN；可配范围／排除／接收缓冲；列表和合计同源，过期不可用 |
| 网络 → 接口、防火墙 | 原生 netifd 支持 Macvlan、多 PPPoE、fw4 软件流量卸载 | 对应旧 Macvlan、多拨、Turbo ACC 的部分功能；双 WAN 与硬件选项按设备验收 |

固件服务集中于路由、DNS、VPN、流量管理和监控。Technitium 使用原生后台和控制台；镜像不包含 Docker、Samba、WebDAV、DDNSTO、下载服务和网易云解锁。

`25.12.6-20261201.1` 内置 Tailscale LuCI `1.2.17-r3`，增加“DNS 集成”的 Technitium 原生条件转发引导与只读诊断；具体域名由管理员配置，不自动重写全局上游，见[使用与验证](tailscale-technitium-dns-20261201.md)。

## 已发布的首页和菜单集成

- 首页网络测速／服务 → FastNet：内置 FastNet 0.8.10、共享 LuCI 认证和应用注册组件；原有“网络 → 网速测试”保留。
- 首页家长控制卡片删除；设备管理的浮动网关页签隐藏。
- “应用过滤”名称及旧 `/services/appfilter` 地址兼容已随 `25.12.6-20261130.1` 的 `luci-app-oaf 7.0-r3` 发布；`25.12.6-20261126.1` 仍为 `7.0-r2` 和旧菜单名称，见[修改说明](appfilter-menu-20261130.md)。
- 限速入口接“网络 → 网速控制（EQoS）”；默认不启用限速。
- SNMP 只读发现保留，采集目标／凭据由部署者配置，通用固件不包含现场值。

FastNet／首页调整自 `25.12.6-20261126` 起发布，菜单调整已随 `25.12.6-20261130.1` 通过新镜像验收；历史 `25.12.6-20261124.3` 镜像没有 FastNet。包级验收、具体版本和回滚见 [维护说明](quickstart-fastnet-20261126.md)。

`25.12.6-20261206.1` 内置 `prowrt-client-traffic 1.0.0-r1`、`luci-app-eqos 1.0.0-r1`、`nlbwmon 2025.06.02~29236be6-r4`、`luci-app-quickstart 0.12.10-r4`、`prowrt-snmp-discovery 1.0.0-r2` 及 `tc-full 6.18.0-r2`。EQoS 保留手工模式，新增逐 IP 固定上限默认关闭；不带现场网段、接口和 200 Mbps 值。[配置、默认值和回滚](client-traffic-eqos-20261206.md)、[完整镜像验收](acceptance-20261206.md)。
