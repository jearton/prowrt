# 25.12.6-20261201.1 DNS 集成与完整镜像验收

本版于 2026-12-06（北京时间）发布；版本日期沿用已完成构建的源码版本号。固件源码为 `29ad4f97407c759aa58fffa5e30bcf81c66b5dd4`，[完整 Linux CI 46659750259](https://github.com/jearton/prowrt/actions/runs/46659750259) 成功。四个原始附件未重打包，483 包精确版本、内核 ABI、根目录权限与镜像身份通过。[CI 与步骤](evidence/firmware-20261201.1/ci.json)、[大小与 SHA256](evidence/firmware-20261201.1/bundle.json)

## 本版变更

1. `luci-app-tailscale 1.2.17-r3` 增加 **服务 → Tailscale → DNS 集成**，引导管理员在 Technitium 原生 Console 配置选定域名的条件转发。
2. 只读显示保存和实际 DNS 接收状态、MagicDNS 后缀与旧 AdGuard 联动状态；提供固定本机 DNS／Tailnet DNS 的 A 查询比较、明确的超时与错误。
3. 沿用登录与既有读权限，不增加匿名权限、写接口、token、cron 或常驻服务；原 Tailscale 标签及旧地址兼容。
4. Technitium、Console 和 Tailscale 核心及生命周期源码未改；不自动设置业务域名或改写全局上游。具体域名、控制面引导和部署策略须由管理员配置并验收。
5. 应用过滤／Tailscale 菜单、FastNet、可选 SNMP、uhttpd 权限检查、连接页分页及 RSS 进程页等既有修复保留；其余包版本不变。

现场同源流量速率与逐 IP 默认固定限速按已确认范围继续留待后续版本，本版未宣称已迁移。配置步骤、接口边界及回滚见[DNS 集成说明](tailscale-technitium-dns-20261201.md)。

## 同一完整镜像的虚拟机验收

完整 CI 在 Linux runner 中从本次镜像全新启动 QEMU，完成以下检查：[原始日志摘要](evidence/firmware-20261201.1/fresh-image.json)。

- 镜像内版本、源码及 APK 版本匹配；IPv6 保持禁用。
- LuCI、Netdata、FastNet、需系统登录的 ttyd、Technitium 控制台及 UDP／TCP DNS 正常；SNMP 默认关闭，无自动 WAN 放行。
- 应用过滤新旧地址、服务下 Tailscale 各标签及隐藏兼容地址可用；无独立 VPN 分类。新增 DNS 状态 RPC 需认证，匿名访问被拒绝。
- 原生 DNSSEC 首启关闭，两条并行加密上游保持证书校验；TCP／UDP 53 重定向、客户端地址保留及开关／升级保留检查通过。
- 243271 字节 YAML 在原生 LuCI 保存、应用、只读比较显示及实际新规则匹配通过；Redir-Host 与 Technitium 联动通过，停止 OpenClash 保留固定上游和本地答案。

本轮完整镜像验收在 CI QEMU 完成，没有在 PVE 或 Mac Chrome 重新安装本镜像。上一版 PVE／Chrome 记录仍独立保留，不能当作本版安装证据。本轮没有修改生产物理机。

## 专项测试与边界

- helper／RPC、原有 AdGuard 联动、实际 BusyBox UDP 查询及隔离 Chrome 页面测试通过；浏览器 RPC 使用明确夹具，不冒充生产 DNS。
- 固定摘要的真实 Headscale 0.29.8、Tailscale 1.104.7、Technitium 15.6.2 在隔离 Linux 环境注册节点，验证 `accept-dns=false` 的 MagicDNS／额外记录、冷／热缓存、断线未缓存名称失败、本地区域应答、配置保持及恢复。[证据](evidence/tailscale-technitium-20261201/live-services.json)
- 同源码主分支[检查 46659748887](https://github.com/jearton/prowrt/actions/runs/46659748887)的仓库与真实服务任务均通过；生产 Headscale 名称和实际部署域名未验证。
- 首轮真实服务测试曾因 `tee` 掩盖断言失败，后增加 `pipefail`，确认只有原生 FWD `lastUsedOn` 运行时间戳变化；仅排除此字段，其余配置继续严格比较。修正后断线及恢复全部通过，隔离资源清理后读回确认删除。完整时间线保留于专项说明。

## 发布与升级

[GitHub 正式版](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261201.1) 的 tag 精确指向编译源码。草稿的说明、四附件名称、大小、SHA256 及 tag 均核对后发布；公开资产 API 不带 Authorization 完整下载并校验。GHCR 按不可变摘要以空 registry 凭据完整下载，SHA256、gzip 及镜像内身份均通过。

[发布身份与附件](evidence/firmware-20261201.1/publication.json)、[GitHub 匿名下载](evidence/firmware-20261201.1/anonymous-release.json)、[GHCR 发布与匿名拉取](evidence/firmware-20261201.1/publisher.json)

升级前备份配置、数据和旧启动盘。本版不迁移 DNS 配置；保留已有 Technitium 区域、Tailscale 节点身份和 OpenClash 联动。回退匹配的 ProWrt Tailscale LuCI `1.2.17-r2` 或旧启动盘可恢复原界面；手工新增区域通过 Technitium 原生页面／API 按对象回滚。第三方包升级会替换 ProWrt 包文件修订，应使用匹配本项目版本；不要整份恢复旧 `/www`、菜单或控制器覆盖连接页与 RSS 修复。物理网口、驱动和传感器仍需目标设备验证。
