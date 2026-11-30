# 25.12.6-20261130.1 菜单更新与完整镜像验收

本版于 2026-12-01（北京时间）发布，版本中的日期沿用本轮源码版本号。固件源码为 `2a5a8fd33c111d86c0aa8da5908a748c4719e15d`，[完整 CI 46450986486](https://github.com/jearton/prowrt/actions/runs/46450986486) 成功；483 包精确版本、内核 ABI、根目录权限及镜像身份检查通过。[CI 证据](evidence/firmware-20261130.1/ci.json)

本次新增范围仅为用户确认的两项菜单调整：

1. `luci-app-oaf 7.0-r3`：主菜单使用“应用过滤”，旧 `/services/appfilter` 作为无标题 alias 进入原生 `/services/oaf`，不创建重复菜单；首页家长控制卡片继续移除。
2. `luci-app-tailscale 1.2.17-r2` 与 `luci-base 26.288.56989~75a306d-r3`：Tailscale 五个节点移至“服务”，旧 VPN 路径保留隐藏 alias；删除基础菜单中的独立 VPN 分类。保持核心、节点身份、ACL、UCI 依赖及默认停用策略。

上一正式版的 uhttpd 异步权限检查、连接页 HTTP 全快照／100 行分页、RSS 进程页、FastNet 和可选 SNMP 等实现保留。5000／10000 连接压力及 RSS 验收见[上一版记录](acceptance-20261127.md)，本轮没有重复这些与菜单无关的场景。现场后续同源流量速率、排序及逐 IP 默认固定限速仍按约定留待下一版。

## 同一原始镜像重新安装

发布四附件均取自上述 CI：EFI 镜像、APK 清单、`build.json`、`SHA256SUMS`。镜像没有修改或重新打包，SHA256 为 `993453893449d30bd1aefcb20704964f1e6814b37ddeb116721c6b2285322350`。[大小和摘要](evidence/firmware-20261130.1/bundle.json)

- 将原始镜像导入新的独立虚拟磁盘，全新启动；没有通过安装 APK 覆盖修正菜单。
- `/rom` 版本、源码和原 CI 附件一致；实际安装 OAF `7.0-r3`、Tailscale LuCI `1.2.17-r2`。
- FastNet、Netdata、ttyd 和 Technitium 默认服务正常；本地 UDP／TCP DNS 通过，IPv6 禁用。
- SNMP 采集仍默认关闭；FastNet 不自动创建 WAN 3200 放行规则。
- 自动化认证 HTTP 检查通过应用过滤新旧两条地址、Tailscale 新旧各五条地址和匿名访问拒绝；服务中仅有一个 Tailscale，基础菜单没有带标题的 VPN 节点。

[新盘安装结果](evidence/firmware-20261130.1/installed-result.json)、[菜单与权限检查](evidence/firmware-20261130.1/appfilter-result.json)

## Mac Chrome

- “服务 → 应用过滤”中文显示正确，原生页和旧地址均呈现同一应用过滤界面。
- “服务 → Tailscale”存在，侧栏没有独立 VPN 分类；设置、接口、对端、日志四页渲染正常，旧根地址兼容。
- 新装 Tailscale 保持关闭；接口无在线项、对端提示服务未运行、日志为空符合停用状态，未注册节点。
- 首页没有家长控制卡片；退出后访问旧 Tailscale 地址要求重新登录。
- 浏览器只读验收前后，应用过滤配置状态一致，Tailscale 仍为关闭。

[浏览器证据](evidence/firmware-20261130.1/browser.json)。测试仅在隔离实验 LAN 进行，没有修改生产配置。

## 流程中断与修正

- 初次旧镜像 DNS 专项回归误执行新菜单检查，旧地址 404；该夹具并未安装新 OAF。已限定菜单检查只运行在完整新镜像上，旧镜像 DNS／ttyd 检查照常执行并通过，没有放宽新镜像断言。初次完整构建在产出镜像前取消。
- 应用过滤单项构建 `46438441455` 成功，但用户随后增加 Tailscale 菜单需求，该构建被替代且未发布；最终发布只使用 `46450986486` 的相同源码和附件。
- Tailscale PR 的精简源码夹具初次缺少基础菜单 JSON，已补入同一固定提交与 SHA256 的输入，连接页／RSS／导航检查全部通过后合并。
- PVE 辅助快照曾因默认停用的过滤配置文件不存在而退出；改为记录 `ABSENT`，没有创建或启用配置。原始固件不变，菜单 HTTP 检查及后续 Chrome 验收通过。
- 首次后台 SSH 浏览器通道随监督进程退出而关闭，未发生认证拒绝；改用受监督前台 SSH 通道。验收完成后通道已关闭，未改 Mac 路由或代理。

## 发布与匿名下载

[GitHub 正式版](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261130.1) 的 tag 指向实际编译源码；四附件在草稿阶段逐项核对大小、SHA256 和说明后发布。公开资产 API 不带 Authorization 头完整下载四附件，摘要、gzip 和身份一致。GHCR 发布工作流用空 registry 配置、无缓存按不可变摘要完整匿名拉取并验证镜像身份。

[发布证据](evidence/firmware-20261130.1/publication.json)、[GitHub 匿名下载](evidence/firmware-20261130.1/anonymous-release.json)、[GHCR 发布与匿名拉取](evidence/firmware-20261130.1/publisher.json)

## 恢复、升级与回滚

测试完成后恢复原实验磁盘、EFI 变量和网卡，移除本轮临时地址／路由／邻居及浏览器通道；9000 运行、9001 停止。EFI 冷恢复在启动前逐字节摘要读回验证。[恢复证据](evidence/firmware-20261130.1/restored.json)

升级前备份配置和数据并保留旧启动盘。菜单调整不修改过滤规则、Tailscale 节点身份或隧道参数。旧书签保留，但升级第三方原版菜单包会替换本项目菜单修订；重新安装匹配的 ProWrt 包或镜像可恢复。包级回滚需匹配恢复 LuCI 基础导航与 Tailscale 菜单；不得整份恢复旧控制器、菜单或 `/www`，以免覆盖连接页及 RSS 修复。

现场直接修改的包文件不会因保留 UCI 自动迁移，首次从旧系统升级时仍须在旧系统准备所需备份清单并按模块迁移。本版未刷写生产物理机，硬件网口、传感器和驱动仍需在目标机器验证。
