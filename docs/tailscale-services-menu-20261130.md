# Tailscale 并入服务菜单

用户要求将 Tailscale 放在“服务”下，并移除没有必要的独立 VPN 顶级菜单。本项已随 `25.12.6-20261130.1` 于 2026-12-01（北京时间）发布；此前开始的仅含应用过滤改动的构建不包含本项，不作为最终发布镜像。

## 修改范围

1. 固件内置 `luci-app-tailscale` 的五个菜单节点改为 `admin/services/tailscale` 及其 `setting`、`interface`、`peers`、`log` 子页，沿用原生视图、排序和 ACL／UCI 依赖。
2. 旧 `admin/vpn/tailscale` 及四个子页保留无标题 alias，呈现对应的原生页面，不创建重复菜单。
3. `scripts/prepare-luci-navigation.py` 校验固定 LuCI 基础菜单 SHA256，只删除内置 `admin/vpn` 分类；其余基础菜单不变。隐式旧路由父节点没有标题，旧书签可用，侧栏不显示 VPN。
4. 固件特定修订号为 `luci-app-tailscale 1.2.17-r2`、`luci-base 26.288.56989~75a306d-r3`；连接页和进程页修复保留。Tailscale 核心及独立开源项目仓库没有修改。
5. 节点身份、登录状态、路由、DNS、OpenClash 绕过和默认停用策略不变；WireGuard 继续在“网络 → 接口”配置。本项不启用隧道、不注册 Tailnet 节点。

## 验证与发布

[完整 CI 46450986486](https://github.com/jearton/prowrt/actions/runs/46450986486) 已通过固定输入、菜单映射、权限依赖与精确包版本检查。原始完整镜像在新虚拟磁盘安装后，新旧各五条路径、匿名保护、服务中的唯一 Tailscale 入口和 VPN 分类移除全部通过；Mac Chrome 验证四个标签页和旧入口。新装 Tailscale 仍停用，没有注册节点。发布使用相同源码和原始四附件，历史附件保持不变；见[最终验收](acceptance-20261201.md)。

PR 初次检查的精简 LuCI 源码夹具没有下载基础菜单 JSON，导航检查因缺少文件停止；已补齐同一固定提交及 SHA256 的输入，继续执行原有连接／RSS 检查和新导航检查，不跳过检查。

## 回滚

保留上一版镜像及配置备份。包级回滚同时恢复对应的 `luci-base` 导航和 Tailscale 菜单包，不整份覆盖 LuCI 状态页、控制器或 `/www`。本项未修改现场设备或 Tailnet。
