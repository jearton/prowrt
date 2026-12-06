# 25.12.6-20261206.1 同源流量与逐 IP 限速验收

本版于 2026-12-06（北京时间）发布。源码 `158346e20fe884ae28000f34776d6c1e40646978` 的[完整 Linux CI](https://github.com/jearton/prowrt/actions/runs/47642374283)通过；484 包精确版本、内核 ABI、根目录权限与镜像身份一致。四附件直接来自同次 CI，未重新打包。[CI 步骤](evidence/firmware-20261206.1/ci.json)、[附件大小及 SHA256](evidence/firmware-20261206.1/bundle.json)

## 本版变更

1. `prowrt-client-traffic 1.0.0-r1`：新增“网络 → 终端流量统计”，按客户端接口／额外 CIDR／排除网段筛选 nlbwmon 累计量，形成约 30 秒平均速率；列表、排序与合计同源，过期显示“—”。自动排除内核全部本机 IPv4，包括动态及手工地址。
2. `luci-app-eqos 1.0.0-r1`：新增默认关闭的逐 IP 固定上限，保留手工模式。管理员选择软件接口、受限和排除网段、每 IP 上传／下载值及私有对端旁路；每 IP 独立 `rate=ceil`，最多 8192 地址，不携带现场网段或 200 Mbps 策略。
3. `nlbwmon 2025.06.02~29236be6-r4`：沿用无 MAC 按 IP 记账修复，增加接收缓冲按内存分档和 5 秒采集适配。保留数据库格式、非默认缓冲配置与本地网络计量定义；不追补历史丢失消息。
4. `luci-app-quickstart 0.12.10-r4`、`prowrt-snmp-discovery 1.0.0-r2`：设备速率与首页合计采用共享缓存，新增有流量但未发现的 IP 只读记录；MAC 留空，首页仅显示“已发现 N 台设备”。SNMP 仍默认关闭。空列表也显示采样状态，双语按钮共用数值排序。
5. `tc-full 6.18.0-r2` 替代 `tc-tiny`；其余包版本保持上一正式版。Tailscale DNS 集成、FastNet、连接页、RSS、Web 权限及菜单修复保留。

[配置、模块路径、日志、迁移与回滚](client-traffic-eqos-20261206.md)。没有修改现役物理机、Technitium 或 Console 源码。

## 同一完整镜像的新盘验收

在 Linux CI 从原始镜像全新启动 QEMU，再以该虚拟机的实际认证会话打开 Chrome 页面，没有先安装 APK 修正镜像。[完整摘要](evidence/firmware-20261206.1/fresh-image.json)

- 原生服务、版本、IPv6 禁用、菜单、认证与匿名拒绝检查通过。
- 真实客户端双向传输形成 nlbwmon 字节增量，列表和合计一致；停采样后超过 15 秒显示不可用。[后端检查](evidence/firmware-20261206.1/client-traffic-live.json)
- 原生 EQoS 启停与实际 TC 队列正常；非法重载保留策略，关闭状态接口事件保留其它服务队列，已存在显式队列时拒绝覆盖。手工本机地址读取通过。
- 原生配置页、条件字段、首页计数、设备上传／下载排序按钮及空列表状态通过；只读页面检查后 EQoS 仍为关闭。[浏览器检查](evidence/firmware-20261206.1/client-traffic-browser.json)
- 既有 UDP／TCP DNS 重定向、243271 字节 YAML 保存／应用、OpenClash Redir-Host 及停止后固定上游检查通过。

## 原生 TC 吞吐

同源码[主分支测试](https://github.com/jearton/prowrt/actions/runs/47642374239)在独立 Linux 网络命名空间中应用实际生成的 1783 地址 TC 规则。两个 IP 同时双向传输，每 IP 设置 40 Mbps，各方向实测约 38 Mbps，合计超过单 IP 上限；排除 IP 与私有对端在 150 Mbps 测试目标下通过。[原始数值](evidence/firmware-20261206.1/eqos-kernel.json)

该吞吐场景使用 CI Linux 内核；完整镜像中的原生生命周期与页面另行通过，不能把前者写成物理接口或现场业务网实测。本轮没有 PVE 或目标硬件安装验收。共享 RSS 页面和连接页既有大规模专项记录保留，没有重复无关故障注入。

## 发现与修正

- 最初 PR 检查遗漏提交新增测试文件，CI 失败；补齐后检查通过。
- 首轮完整候选 `6786d04` 的包清单及后端验收通过，但浏览器只查中文“上传”，实际英文按钮导致超时；改为稳定字段选择器并核对双语文本，补齐空列表采样状态读取。
- 同轮代码复查发现关闭 EQoS 时 ifup 可能进入旧停止路径，及本机地址仅覆盖 netifd 的边界；修正事件前置条件与完整内核地址读取，并增加真实新镜像断言。旧候选未发布，最终重建包含全部修正的源码。

## 发布、升级与回滚

[GitHub 正式版](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261206.1)的 tag 精确指向编译源码。草稿说明与四附件逐项核对后发布；GitHub 公开资产 API 无 Authorization 完整下载校验。GHCR 用空 registry 配置按不可变摘要完整匿名拉取，SHA256、gzip 与镜像内身份通过。

[发布与身份](evidence/firmware-20261206.1/publication.json)、[GitHub 匿名下载](evidence/firmware-20261206.1/anonymous-release.json)、[GHCR 发布与完整匿名拉取](evidence/firmware-20261206.1/publisher.json)

升级前备份配置、nlbwmon 数据库和旧启动盘，停用旧现场采样器。新装限速默认关闭；旧显式 `lingjing_per_ip=1` 且缺少新字段时才迁移，保留速率和范围。现场包文件不会因保留 UCI 自动迁移，不要整份恢复旧 `/www`、控制器或 EQoS 脚本。首次升级的旧系统备份清单须在旧系统准备。回滚优先旧启动盘；包级回滚需匹配共享统计、QuickStart、摘要、EQoS 和 nlbwmon init，避免覆盖后续数据库。

物理网口、驱动、硬件吞吐和传感器仍需在目标机器验证；未经过 OpenWrt 的流量不可见。本统计沿用 nlbwmon 本地网络定义，默认排除私有对端流量，不能直接等同于接口全部流量。
