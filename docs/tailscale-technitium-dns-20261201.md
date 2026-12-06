# Tailscale 与 Technitium 的固定条件转发

本项已随 [`25.12.6-20261201.1`](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261201.1) 于 2026-12-06（北京时间）发布到完整固件。`25.12.6-20261130.1` 原始附件保持不变。本次在内置 `luci-app-tailscale 1.2.17-r3` 增加配置引导与只读诊断；Technitium 后台、technitium-console、Tailscale 核心、服务启停脚本和 DNS 默认配置均未修改。

## 配置由谁管理

| 配置对象 | 管理位置与责任 |
| --- | --- |
| 客户端 DNS 入口、广告过滤及本地区域 | Technitium；客户端统一查询它 |
| Tailnet / Headscale 指定名称的条件转发区域 | 管理员通过 Technitium 原生控制台维护 |
| MagicDNS 名称及 Headscale 下发的业务记录 | 对应 Tailscale / Headscale 控制面；不用本地重复记录遮蔽 |
| 启用 OpenClash 联动后的全局上游 | 既有 OpenClash 联动管理，停止时保持固定 Mihomo 上游 |
| 国内外公网分流、国外 DNS 代理组 | 原生 OpenClash / Mihomo DNS 设置，由用户选订阅已有组 |
| 客户端 TCP/UDP 53 重定向、DNS 监听访问 | OpenWrt 防火墙 |

同一个配置对象保持一个写入方。Tailscale 新页面不保存任何 DNS 配置，不自动申请 API token，不增加轮询、cron 或常驻服务。

## 原生控制台的配置步骤

1. 在运行 Tailscale 的路由器上确认 MagicDNS 后缀；该后缀在新页面显示，读不到时显示“暂无”，不会代填现场域名。
2. 在 Technitium 的区域管理创建 **Conditional Forwarder** 区域，将明确选定的后缀／名称交给 `100.100.100.100`，协议为 UDP。沿用 [Technitium 原生条件转发](https://technitium.com/dns/help.html)，不用额外 DNS app 或后台补丁。
3. 对 Headscale 业务域名分别确认名称、预期地址及未命中记录的行为。公共和私有名称混用的整域不能直接套用：需验证公网名称、未知名称及控制服务器名称，防止错误答案或转回同一个 Technitium。优先缩小到明确子域或名称，不能只凭一个已存在名称成功就扩大范围。
4. 确认控制面和代理节点在隧道建立前可解析，再在**这台路由器**关闭 Tailscale“允许 DNS”（`accept_dns`），运行值应与保存值分别核对。普通客户端不随之批量改动。[官方说明](https://tailscale.com/docs/reference/faq/dns-resolv-conf)确认 MagicDNS 启用时，`accept-dns=false` 不妨碍本机 Quad100 回答 MagicDNS 名称；Headscale 额外业务记录及公共未命中转发仍需在实际控制面验证。
5. 启用 OpenClash 时保持“保护 Tailscale 流量”开启；公网查询继续遵循既有联动和原生 DNS 分流。

`100.100.100.100` 是同一台路由器内的 Tailscale DNS，不能直接下发给没有 Tailscale 客户端的普通终端充当中心 DNS。两服务之间按域名转发，不会改变客户端统一使用 Technitium 的入口。

Tailscale 不可用时保留条件转发区域；无法由本地区域或所允许缓存回答的内网查询失败，不切到公共 DNS。OpenClash 停止时同样保持原有固定上游策略。这些行为由持久配置实现，不在上下线时反复重写上游、删除区域或全量清缓存。

## 页面、接口和输出

- 页面：**服务 → Tailscale → DNS 集成**，URL `/cgi-bin/luci/admin/services/tailscale/dns`。旧 `/admin/vpn/tailscale/dns` 为隐藏兼容 alias，原有四个标签页及旧地址保持。
- 打开 Technitium 设置的链接进入已有 LuCI 入口，再由该页打开控制台。原有 AdGuard 自动切换继续位于“全局设置 → AdGuard DNS”，默认设置不变。
- `luci.tailscale.dns_integration_status`：只返回保存的 `accept_dns`、守护进程实际 `CorpDNS`、运行状态、MagicDNS 后缀及旧 AdGuard 自动切换是否启用。守护进程不可用时运行值为 `unknown`，不把保存值冒充生效值。原始 prefs、私钥、peer 清单不返回客户端。
- `luci.tailscale.dns_integration_query`：接受完整 ASCII／Punycode 域名及一个预期 IPv4 地址；仅向固定的本机 `127.0.0.1:53` 与 `100.100.100.100:53` 发起 A 查询。每条查询限时 3 秒，不允许指定远程解析器、命令或端口。
- CLI：`/usr/sbin/tailscale_dns_diagnostics status`；`/usr/sbin/tailscale_dns_diagnostics probe host.example.test 192.0.2.2`。示例是保留测试域／地址，不是预设业务记录。CLI、RPC 与页面均只读取状态或发起查询，查询可按正常解析行为填充缓存。
- 结果明确区分预期地址存在、预期地址缺失、失败／超时、条目超限。最多返回 64 条 IPv4 应答，超限不会显示通过；只匹配答案段，不把解析器自身地址误判为答案。
- 两条查询均出现预期 IP，仅证明此次两条 A 应答包含该地址；未验证缓存未命中、实际转发区域配置、其他名称、AAAA／TXT 等类型，也不能证明完整 DNS 架构验收通过。页面明确显示此边界。
- RPC 仅加入既有 `luci-app-tailscale` 的读权限，沿用登录与 ACL；未增加匿名、UCI 写入或任意命令执行权限。没有“保存／应用”按钮，没有后台日志或持久化诊断历史；查询结果直接显示在页面，失败不会伪装成登录失效。

## 验证状态

已完成本地 shell／JS 语法、中文翻译目录、8 项真实 helper／RPC 测试及原有 RPC／设置页测试。新增 Linux CI 检查包括实际 BusyBox UDP 查询、匹配／错误答案／NXDOMAIN，以及隔离 Chrome 中的表单、重复请求阻断、失败恢复和只读行为。[源码与隔离服务 CI](https://github.com/jearton/prowrt/actions/runs/46658672491)已执行通过。

基础解析器和浏览器 RPC 是显式夹具。另已使用固定摘要的 Headscale 0.29.8、Tailscale 1.104.7、Technitium 15.6.2，注册隔离节点并实际验证：`accept-dns=false` 时 MagicDNS 与额外记录解析、冷／热缓存、断线后未缓存查询失败、本地区域继续应答、配置保持及无需重新注册的恢复。[真实服务证据](evidence/tailscale-technitium-20261201/live-services.json)。这不是生产 Headscale 配置或完整新镜像验收。当前没有配置生产 Technitium、修改真实域名、登录 Tailnet 或重启生产服务。真实部署仍需选择域名，验证正确答案、未命中记录、公共名称、控制面引导解析以及断线时的行为。

完整镜像另由 [Linux CI 46659750259](https://github.com/jearton/prowrt/actions/runs/46659750259) 全新 QEMU 启动验收，包含新旧 DNS 菜单、已认证状态 RPC 和匿名拒绝；四附件及 GHCR 匿名下载校验见[本版验收](acceptance-20261201.1.md)。本轮没有在 PVE 或 Mac 浏览器重新安装此镜像；隔离浏览器测试、真实服务测试和完整镜像测试分别记录。

## 升级与回滚

本版包升至 `luci-app-tailscale 1.2.17-r3`，严格包清单同步更新；完整镜像的菜单检查增加新旧 DNS 页面。其余包版本不变，未修改历史 manifest；VERSION 已单独更新，不对已发布镜像进行替换。

本次没有配置迁移。回退至匹配的 ProWrt `1.2.17-r2` 菜单包可恢复原界面；原有 UCI、节点身份、DNS 区域和 OpenClash 联动保持。若部署者另外手工配置条件区域，应先备份对应区域，通过 Technitium 原生页面/API 按目标对象恢复，不能整份回灌旧配置覆盖并发修改。

首轮真实服务 CI 的 `tee` 管道曾掩盖断言失败，已启用 `pipefail`；修正后真实失败明确将任务标红。差异证据显示只有 FWD 记录原生的 `lastUsedOn` 随查询更新，现仅排除此运行时间戳，其余字段和全局上游仍严格比较。后续恢复连接场景亦通过，测试容器和网络删除后均读回确认不存在。
