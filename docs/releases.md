# 固件发布与下载

最新正式版为 [25.12.6-20261206.1](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261206.1)，于 2026-12-06 发布（北京时间）。

- 同源终端流量：可配置接口／网段／排除和缓冲，列表、数值排序与合计同用 nlbwmon 缓存，约 30 秒平均，过期显示“—”，排除本机全部 IPv4。
- 逐 IP 默认固定限速：可配置软件接口、受限／排除网段及双向上限，默认关闭；无现场网段或 200 Mbps 默认值，保留手工模式。
- [完整 CI](https://github.com/jearton/prowrt/actions/runs/47642374283)的 484 包、ABI、权限、身份及原始镜像全新 QEMU／Chrome／真实流量验收通过；独立 Linux TC 两 IP 双向吞吐及旁路通过。
- GitHub 四附件匿名完整下载校验通过；[GHCR 发布与空凭据完整拉取](https://github.com/jearton/prowrt/actions/runs/47650394224)通过。
- 源码 `158346e20fe884ae28000f34776d6c1e40646978`；[验收与实际边界](acceptance-20261206.md)、[配置和升级回滚](client-traffic-eqos-20261206.md)。未刷写生产设备。

```sh
oras pull ghcr.io/jearton/prowrt:v25.12.6-20261206.1
sha256sum -c SHA256SUMS
```

不可变引用：`ghcr.io/jearton/prowrt@sha256:14e394d1c355c6fc726dc73a3fd1d26881ac41ea1ea94204761a38d5ae35a8d7`。[发布证据](evidence/firmware-20261206.1/publication.json)

## 25.12.6-20261201.1 历史摘要

上一正式版为 [25.12.6-20261201.1](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261201.1)，于 2026-12-06 发布（北京时间）；版本日期沿用编译源码版本号。

- 新增“服务 → Tailscale → DNS 集成”：Technitium 原生条件转发引导与只读查询比较；具体域名仍由管理员在 Console 配置。
- 内置 `luci-app-tailscale 1.2.17-r3`；保留旧 AdGuard 功能及已发布修复，不修改 DNS 后台／Console／核心或自动重写全局上游。
- [完整 Linux CI](https://github.com/jearton/prowrt/actions/runs/46659750259)的 483 包、ABI、权限和身份通过，同一镜像全新 QEMU 启动及服务／菜单／认证验收通过；隔离 Chrome 和真实 Headscale／Tailscale／Technitium 专项通过。本轮未在 PVE 或 Mac 浏览器安装该镜像。
- GitHub 四附件匿名完整下载摘要一致；[GHCR 发布与空凭据完整拉取](https://github.com/jearton/prowrt/actions/runs/47633338521)的 SHA256、gzip、镜像内身份通过。
- 源码 `29ad4f97407c759aa58fffa5e30bcf81c66b5dd4`；[验收、配置边界与升级说明](acceptance-20261201.1.md)。现场同源流量速率和逐 IP 默认固定限速仍留待后续版本。

```sh
oras pull ghcr.io/jearton/prowrt:v25.12.6-20261201.1
sha256sum -c SHA256SUMS
```

不可变引用：`ghcr.io/jearton/prowrt@sha256:6910c7e0b15af54c90b3e64693075aceb2997be370a877a089d5086404bde914`。[发布证据](evidence/firmware-20261201.1/publication.json)

## 25.12.6-20261130.1 历史摘要

上一正式版为 [25.12.6-20261130.1](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261130.1)，于 2026-12-01 发布（北京时间）。

- “应用过滤”统一菜单名称并兼容旧地址；Tailscale 移至“服务”，旧书签保留，独立 VPN 分类移除。
- 内置 `luci-app-oaf 7.0-r3`、`luci-app-tailscale 1.2.17-r2` 和 `luci-base 26.288.56989~75a306d-r3`；上一版连接页、RSS 与 Web 修复保留。
- [完整 CI](https://github.com/jearton/prowrt/actions/runs/46450986486)、483 包精确版本、ABI、权限和身份通过；同一原始镜像新虚拟盘安装及 Mac Chrome 菜单／访问保护验收通过。
- GitHub 四附件匿名完整下载校验通过；[GHCR 发布及空凭据完整拉取](https://github.com/jearton/prowrt/actions/runs/46464670320)的 SHA256、gzip、镜像内身份通过。
- 源码 `2a5a8fd33c111d86c0aa8da5908a748c4719e15d`；[本轮验收、流程中断与升级边界](acceptance-20261201.md)。现场同源流量速率和逐 IP 默认固定限速仍留待下一版。

```sh
oras pull ghcr.io/jearton/prowrt:v25.12.6-20261130.1
sha256sum -c SHA256SUMS
```

不可变引用：`ghcr.io/jearton/prowrt@sha256:10f49a35411647a314d8de53edc7c2645ea3d93edbc6e6979cc30f0796eff6bc`。[发布证据](evidence/firmware-20261130.1/publication.json)

## 25.12.6-20261126.1 历史摘要

上一正式版为 [25.12.6-20261126.1](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261126.1)，于 2026-11-27 发布（北京时间）。

- 加入 uhttpd 异步权限检查、连接页认证 HTTP 全列表／100 行分页，以及 RSS 进程页一位小数、5 秒更新和数值排序。
- [完整 CI](https://github.com/jearton/prowrt/actions/runs/45874343349)、原始镜像新盘安装、Mac Chrome 和 5000／10000 条真实连接验收通过，483 包精确清单及身份一致。
- 发布四附件与原件摘要一致；公开资产 API 匿名完整下载，以及 [GHCR 空凭据完整拉取](https://github.com/jearton/prowrt/actions/runs/45884609070)的 SHA256、gzip、镜像内身份通过。
- 源码 `85a30565889bce41518be49b58c25e1d15645b24`；本轮测试夹具中断及升级边界见[完整验收](acceptance-20261127.md)。现场同源流量速率和逐 IP 默认限速仍需单独迁移，RSS 本次已纳入。

```sh
oras pull ghcr.io/jearton/prowrt:v25.12.6-20261126.1
sha256sum -c SHA256SUMS
```

不可变引用：`ghcr.io/jearton/prowrt@sha256:e87cf42a65480a59d15e22f4dc930f4f8d85a41ee2024046018993c3f5a410a9`。[发布证据](evidence/firmware-20261126.1/publication.json)

## 25.12.6-20261126 历史摘要

上一正式版为 [25.12.6-20261126](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261126)，于 2026-11-26 发布。

- GitHub Actions 完整编译，483 包版本、内核 ABI、权限和身份校验通过。
- [同镜像独立 CI 验收](https://github.com/jearton/prowrt/actions/runs/45707970121)通过；PVE 新盘全新安装同一原始镜像，Mac Chrome 的登录、终端、实时监控、FastNet、EQoS 入口及 SNMP 兼容检查通过。
- GitHub 四个原始附件的摘要一致，发布后匿名完整下载与 gzip 检查通过。
- [GHCR 发布及空凭据匿名完整下载](https://github.com/jearton/prowrt/actions/runs/45709334116)通过；按 OCI 摘要重新拉取并验证镜像内身份及 SHA256。
- 首次构建 run 在终端立即重连时出现一次握手中断，原因未定位；同镜像复验没有修改源码、终端权限或验收断言，详见[验收记录](acceptance-20261126.md)。
- 本版加入 FastNet／首页／可选 SNMP 适配，现场同源流量速率与逐 IP 默认限速留待下一版。升级不能自动保留现场直接修改的包文件，见[升级边界](quickstart-fastnet-20261126.md#本版与现场后续功能的边界)。

```sh
oras pull ghcr.io/jearton/prowrt:v25.12.6-20261126
sha256sum -c SHA256SUMS
```

不可变引用：`ghcr.io/jearton/prowrt@sha256:e6de69e586baa0ea93444a14c63863ae36a4b724893097346193cf009e0c2d85`。固件源码为 `884bd6a78c4c8ae00cacf83d7b388f803172330b`。[发布证据](evidence/firmware-20261126/publication.json)、[匿名 GitHub 文件校验](evidence/firmware-20261126/anonymous-release-result.json)

## 25.12.6-20261124.3 历史摘要

上一版 [25.12.6-20261124.3](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261124.3) 于 2026-11-25 发布。GitHub 四个附件与原始 CI 文件摘要一致；[同镜像 VM 验收](https://github.com/jearton/prowrt/actions/runs/45484345242)和[GHCR 发布／匿名完整下载](https://github.com/jearton/prowrt/actions/runs/45485067335)通过。473 包版本及内核 ABI 严格校验通过，243271 字节的 YAML 保存、应用与实际规则匹配通过。[发布证据](evidence/firmware-20261125/publication.json)

```sh
oras pull ghcr.io/jearton/prowrt:v25.12.6-20261124.3
sha256sum -c SHA256SUMS
```

不可变引用：`ghcr.io/jearton/prowrt@sha256:951189eebae8993a9d2d0c72a6001e780cf9faa26f7009a0faa700030818502c`。

固件源码为 `df758efba11bea310f72580255423d4cbe189c93`，验收程序提交单独记录。原完整构建 run 因读取测试 Cookie 的问题在验收阶段标红，镜像编译及清单通过；修正测试登录方式后复验原镜像，没有改动固件内容。另一次终端握手中断未复现，已保留记录，未放宽终端权限或测试断言。硬件与物理网口仍须在目标机器验收。

## 历史发布与通用下载说明

ProWrt 在 GHCR 仅发布一种制品：定制固件包，包含 EFI 镜像、APK 软件包清单和 SHA-256 校验和。统一路径为 `ghcr.io/jearton/prowrt`，正式版和 CI 候选用 tag 区分。使用 ORAS 下载并核对校验和：

```sh
oras pull ghcr.io/jearton/prowrt:v25.12.6-20261120.2
sha256sum -c SHA256SUMS
```

历史 `25.12.6-20261120.2` 的不可变下载引用：

```sh
oras pull ghcr.io/jearton/prowrt@sha256:225bfe83d665046f748fc822b323f68493b15f20036b535bfb575b04950ed31a
```

2026-11-23 的[发布验收](https://github.com/jearton/prowrt/actions/runs/45124061421)已通过：使用空 registry 凭据配置匿名完整拉取，再核对 SHA-256 和 gzip 完整性。三个文件与两条旧路径的内容完全一致，详见[发布证据](evidence/ghcr-root-20261123/publication.json)。此次只调整发布路径，固件内容和版本不变。

此前 `/firmware` 路径的不可变下载引用继续保留：

```sh
oras pull ghcr.io/jearton/prowrt/firmware@sha256:6da4b4c51cd088e2afb5e2aafdd551b24f25881abd2058f69499a529c9822c9a
```

也可以从 [v25.12.6-20261120.2 的 GitHub Release](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261120.2) 直接下载镜像和 SHA-256。

安装或升级前，先在隔离环境复验 EFI 启动、IPv6 禁用、LuCI 和 DNS。保留旧磁盘和配置备份。具体步骤见[固件方案](firmware.md)。

本次镜像由 189 Linux 构建并在独立 VM 全新安装，完成 Netdata 预置概览的离线、无云账号、独立 Chrome/Safari 与重启验收。[本轮记录与截图](netdata-overview-acceptance-20261120.md)。完整源码 CI 构建和发布附件/GHCR 校验属于独立流程，不能将浏览器 CI 通过表述为完整源码 CI 已完成。

本次[GHCR 发布工作流](https://github.com/jearton/prowrt/actions/runs/44681488699)已完成：下载 Release、核对 tag 上清单、推送 OCI，并按摘要重新拉回验证。匿名访问也已核对 7 个 Release 附件摘要及 3 个 OCI layer。[发布证据](evidence/netdata-overview-20261120/publication.json)。当时发布的旧命名空间不可变引用（改名后继续保留）：

```sh
oras pull ghcr.io/jearton/openwrt-pro/firmware@sha256:18298a9616ea62f169e96cdfe7b7e475e988bc11e7e69f23d231d1edc65b2308
```

本次源码版本的[完整源码 CI 重建](https://github.com/jearton/prowrt/actions/runs/44681072770)已成功，独立于此前完成的 189 构建与最终镜像 VM 验收。

上一版 [v25.12.6-20261120](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261120) 的附件和 OCI 摘要保持不变。

## ProWrt 改名与历史发布

2026-11-23 项目更名为 ProWrt，仓库为 `jearton/prowrt`。改名阶段使用 `ghcr.io/jearton/prowrt/firmware`，随后统一简化为 `ghcr.io/jearton/prowrt`；正式版与 CI 候选均发布到该单一固件制品路径。此前两条 `/firmware` 路径的版本和摘要保留。已有 Release、Git tag、附件名称、内容和校验和不变。新命名空间可以使用同一历史版本标签重新发布经过校验的附件；OCI 来源等元数据随仓库名变化，新 OCI manifest 摘要须单独核对，不能沿用旧摘要。改名阶段已通过[发布与回拉](https://github.com/jearton/prowrt/actions/runs/45121685855)、[空凭据匿名全量拉取](https://github.com/jearton/prowrt/actions/runs/45122617287)以及[首次启动回归](https://github.com/jearton/prowrt/actions/runs/45122212857)。详见[迁移与验证](prowrt-rename-20261123.md)。

当前路径调整、历史保留和匿名下载校验见 [GHCR 路径记录](ghcr-root-20261123.md)。

## 持续集成

推送到 main 或创建 PR 后，GitHub Actions 检查清单摘要、Netdata 补丁、构建缓存边界、固件身份检查和 Compose 的回环端口映射。完整构建加入持久下载与 ccache，输出阶段耗时，但不跳过完整编译和隔离启动检查。[缓存和版本机制](build-cache-and-version.md)

新增版本机制的发布包包含镜像、APK 清单、`build.json` 和 `SHA256SUMS`。发布工作流核对外部校验和、gzip、tag / VERSION / 源码提交，并从实际磁盘根分区读取内嵌身份与附件比较；发布为 GHCR 同名版本后按 OCI 摘要拉回核验。历史 tag 使用各自原有的三文件流程。发布后再用空 registry 凭据配置匿名解析、按摘要拉取并复验；手动执行时可启用 `verify_only`，只检查已有公开制品，不重新推送或改写版本。

## 25.12.6-20261124.2 候选

尚未发布。候选包含以下改动：

- 独立锁定 Zashboard 3.30.0 和 MetaCubeXD 1.276.0，保留官方稳定 Mihomo 1.19.34。用户已确认面板交互验收通过。
- 扩展 OpenClash 原生「本地 DNS 劫持」下拉列表，增加 Technitium／AdGuard Home 转发，支持多来源区域与多个本机 DNS 地址。
- 启动时校正主 DNS 上游，停止时不恢复公共上游；新装尚未有效启动 OpenClash 前，继续使用 Technitium 原有公共上游。
- DNS 分流使用原生 DNS 服务器、域名策略与覆写脚本预设，用户首次选择订阅已有代理组，不写死组名。
- 修复大于 100 KiB 的源／只读运行 YAML 提交问题，保留原生 CSRF 和普通字段上限。
- 独立维护补丁、构建兼容性检查、APK 精确版本约束，阻止未适配的一键插件更新覆盖集成。
- 包含前序 DNS 默认策略、版本元数据和构建缓存调整。

[DNS 集成、验证边界与回滚说明](openclash-dns-integration-20261124.md)、[面板打包记录](openclash-dashboards-20261124.md)和[逐项补丁清单](../patches/README.md)分别维护。

正式发布必须使用包含面板改动的同一干净源码提交构建，并完成镜像身份、包清单、全新启动、隔离服务验证及匿名下载校验。先前成功的 CI 构建不包含本次面板更新，不能作为该候选的发布附件。

## 25.12.6-20261124.3 正式版

此版在 `.2` 源码基础上新增以下修复；已发布，验收和下载见本文开头。不要把 `.2` 的 CI 产物当作包含这些修复的镜像。

- nlbwmon r3 后台：三层终端缺 MAC 时立即记录 IP 与计数，固定容量短期失败缓存，保留先于 NEW 的观测增量。
- luci-app-nlbwmon r3：未知 MAC 按 IP 展示、明细及协议家族分组，完整 IP 名称。
- luci-app-quickstart 0.12.10-r2：空 ARP 列表兼容、多接口只读发现、真实错误提示；Go 二进制不修改。
- 189 Linux 独立构建 APK，在克隆 VM 和 Mac Chrome 上完成相关验收。与本次无关的 Netdata 保持原样。
- 补齐 DNS 联动所需 `ruby-json` 的传递依赖清单：固定配方声明 `ruby-ostruct`、`ruby-set`，后者依赖 `ruby-tsort`。此前 `.2` 的完整编译已完成，但最终包清单因这三个未登记依赖拒绝导出；不是编译器失败，亦未发布该镜像。新清单继续逐包精确核对，不放宽未知差异。

[nlbwmon 证据与回滚](nlbwmon-routed-hosts-20261124.md)、[QuickStart 证据与回滚](quickstart-devices-20261124.md)分别维护。2026-11-25 用户确认继续提交、完整构建、同镜像 VM 验收及发布。包验收不等同于完整镜像验收。

## 发布下一版

1. 在构建前修改 `VERSION`，提交本次源码和配置；从干净的提交按[构建步骤](firmware.md)在 Linux 构建和验收固件。构建产物内含该提交及版本。历史 `manifests/` 继续作为包版本基线，允许差异由构建脚本显式维护；新镜像的最终摘要使用构建产物自己的 `SHA256SUMS`，不要为写入镜像摘要再创建一个提交并把它误当成镜像源码。
2. 对实际构建的同一个源码提交创建 `v` 加 `VERSION` 的 Git tag，例如 `v25.12.6-20261123.1`。不能把候选产物挂到另一个提交上发布。
3. 用同名 tag 创建 GitHub Release，将同一次验收产物的以下四个文件原样上传并发布：
   - `openwrt-x86-64-generic-squashfs-combined-efi.img.gz`
   - `openwrt-x86-64-generic.manifest`
   - `build.json`
   - `SHA256SUMS`
4. 查看 **Publish ProWrt firmware to GHCR** 的 Actions 日志。重新发布已存在的 Release 可通过工作流的手动触发入口执行。新的固件内容使用新版本 tag。

完整定制版的构建入口为 **Build full firmware and publish candidate**。工作流在 GitHub 托管的 Linux x86_64 runner 上编译，对照已发布的 APK 清单和构建脚本声明的差异逐项检查名称与版本，并验证所有内核模块的 ABI。通过后生成 `ci-运行编号-尝试次数` 的 GHCR 候选镜像。手动重跑从 Actions 的 workflow_dispatch 入口进入。命名 Release 的发布流程见上文。首次创建的 GitHub Package 默认私有，公开仓库的所有者可在该 Package 的设置里将它切换为 Public。[GitHub Packages 可见性说明](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility#configuring-visibility-of-packages-for-your-personal-account)

## 已编译镜像的独立复验

`Verify an existing full firmware image` 手动工作流只接受本仓库 main 的完整构建 run，按原始源码提交下载对应镜像并校验 SHA256、内嵌身份和源码；用当前验收程序启动同一镜像，不改固件内容。报告分别记录固件提交和验收程序提交。仅在通过后可创建未发布的 Release 草稿，正式发布仍在最终审阅后执行。

2026-11-25 首次完整镜像包含 473 个匹配版本的包，清单和 ABI 校验已通过。后续验收程序使用 Python MozillaCookieJar 读取 curl 的 HttpOnly Cookie 时没有建立会话，访问 OpenClash 页面返回 403；改为通过原生 LuCI 登录取得 Cookie，不修改设备权限或跳过页面检查。此次复验保留原镜像源码身份。
