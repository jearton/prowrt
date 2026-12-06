# 同源终端流量统计与逐 IP 默认固定限速

本项已随 [`25.12.6-20261206.1`](https://github.com/jearton/prowrt/releases/tag/v25.12.6-20261206.1) 发布。现场实现来自灵境网络仓库 `63541d0df52fb9eb133971eb9bdf739ea2d7025f` 的 `network/scripts/openwrt-traffic` 与 `openwrt-eqos`，本版重写接口／网段解析与通用校验，不携带现场 IP、交换机凭据、代理组或带宽值。

## 终端流量

- **网络 → 终端流量统计**：选择客户端逻辑接口、额外客户端 CIDR、排除网段和接收缓冲档位。默认采集 `lan`，跨三层业务网段需管理员选择。
- 后台每 5 秒读取 `nlbw -c json -g ip`；最多 7 个单调时钟快照形成约 30 秒滑动平均。设备列表、速率排序及合计使用同一份累计源，不读取 Mihomo 连接或逐请求扫描 conntrack。
- 本机全部 IPv4 地址自动排除（含 Tailscale 等动态接口及手工地址）；选定范围外 IP 不混入终端合计。相同 IP 的统计行合并。新 IP、月切换、计数回退或范围变更重新建基线，15 秒未更新显示“—”。
- 计量范围沿用 nlbwmon 的本地网络定义；默认私有网络间流量不计入这份互联网统计。未经过 OpenWrt 的流量不可见，不能直接与接口总流量或运营商计费对比。
- 上传／下载按原始 B/s 排序、先全列表排序再分页、缺值置后；显示 KiB/MiB、汇总 Mbps。新出现的有流量 IP 可只读补入，MAC 留空。首页仅“已发现 N 台设备”，来源在提示中，不宣称在线。
- 接收缓冲自动档：低于 512 MiB RAM 为 512 KiB，512 MiB 起 2 MiB，1 GiB 起 4 MiB，4 GiB 起 16 MiB；保留 nlbwmon 非默认值。新设置不能超过 RAM 的 1/32。只在统计服务启动时按需提高 rmem_max，不降低系统已有上限、不永久覆盖全机 sysctl。
- 配置 `/etc/config/prowrt_traffic`，服务 `/etc/init.d/prowrt-traffic`，缓存 `/tmp/prowrt-traffic/rates.json`；日志 `logread -e prowrt-traffic` 与 `logread -e nlbwmon`。原数据库保留，丢失的历史消息不追补。

## 逐 IP 默认固定上限

- **网络 → 网速控制（EQoS）**：保留手工模式，新增“逐 IP 默认固定上限”。默认关闭，不为新装系统自动限速。
- 可选客户端软件逻辑接口、受限 IPv4 CIDR、排除 CIDR、每 IP 上传／下载上限及私有地址对端旁路；解析逻辑接口实际设备，不固定 br-lan/br-core。最多 8192 个有效地址，/31 与 /32 保留全部地址。
- 每个 IPv4 地址独立 HTB `rate=ceil`，个别手工 device 规则可覆盖范围内 IP；范围外覆盖拒绝应用。与 ARP、SNMP、DHCP 是否已发现无关。多个 IP 可以同时达到各自上限，仍受真实总带宽约束。
- 使用 /24 与末字节哈希分桶，不按每包线性扫描全部主机。下载按目的 IP；上传只将选定源范围送专用 IFB。范围外、排除网段默认通过；私有对端可选旁路。没有 IPv6 限速、动态公平分配或最低带宽保证。
- 先验证配置并生成全部 TC 规则，再更新本服务队列。配置非法或接口不可用时保留既有策略；安装失败尝试恢复上次成功规则。拒绝覆盖其它服务的显式队列，不扫描删除全机 HTB；同一软件接口不能同时运行 SQM/EQoS Plus。
- 配置 `/etc/config/eqos`；既有 init／UCI reload／选定接口 ifup 触发；运行器 `/usr/libexec/prowrt-eqos`，生成器 `/usr/libexec/prowrt-eqos-compile`，状态 `/var/run/prowrt-eqos/status.json`。页面区分保存值和实际应用值，日志 `logread -e prowrt-eqos`。

## 升级和回滚

配置通过 conffiles／keep.d 保留；旧现场显式 `lingjing_per_ip=1` 且不存在新字段时才迁移为 `per_ip_default=1`，保留速率及 CIDR；新装不触发。旧 raw device 可唯一映射到逻辑接口时转换，其余保留并在运行时验证。

现场包文件、旧采样服务、直接修改的控制器和 /www 不会因保留 UCI 自动移植。旧系统升级前须备份配置、nlbwmon 数据库及旧启动盘，并停用旧现场采样器，避免双采样；不要整份恢复旧控制器／EQoS 脚本覆盖新模块。通用配置中由管理员导入现场客户端范围并确认本机地址排除。新 keep.d 不能追溯改变旧系统生成的备份。

回滚优先旧启动盘；包级回滚需匹配 QuickStart、SNMP 摘要、EQoS、统计模块和 nlbwmon init 版本，先停本服务队列／采样，再恢复匹配包与已备份配置，不覆盖后续新增流量数据库。

## 验收状态

纯逻辑、Linux 原生 TC 两 IP 同时双向吞吐、排除／私有旁路，以及同一完整镜像全新 QEMU 启动、认证 Chrome 页面、配置保护和真实字节采样已通过。GitHub／GHCR 匿名完整下载通过；详见[本版验收](acceptance-20261206.md)。没有修改现役物理机，硬件接口与吞吐仍须目标机器验证。

设备列表按原始 B/s 数值排序，中文和英文界面均使用相同排序逻辑。空设备列表仍读取采样状态，显示未就绪或过期提示。
