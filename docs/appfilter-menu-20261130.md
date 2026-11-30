# 应用过滤菜单和旧地址兼容

## 来源与原因

用户提供的 Bleach OpenWrt [插件列表](https://openwrt.mpdn.fun/?dir=%E6%8F%92%E4%BB%B6%E5%88%97%E8%A1%A8)将“应用过滤”映射到 `luci-app-oaf`；其[来源仓库](https://github.com/bleach1991/lede)引用 [destan19/OpenAppFilter](https://github.com/destan19/OpenAppFilter)。原固件实际使用的版本和提交未验证。

ProWrt 固定的 OpenAppFilter 来源为 `0814b87f57181ef238b9a21604c999e98de73cf2`，调整前的已发布包为 `luci-app-oaf 7.0-r2`。其主菜单使用 `Parental Control`，中文翻译为“OAF行为管理”；当前原生路由为 `/cgi-bin/luci/admin/services/oaf`。QuickStart 原首页“家长控制”卡片使用 `/cgi-bin/luci/admin/services/appfilter`，存在名称和地址差异。

## 当前源码修改

1. `sources/full/package/custom/luci-app-oaf/luasrc/controller/oaf.lua` 主菜单改用已有 `App Filter` 翻译，中文显示“应用过滤”，保留原生页面和排序位置。
2. 在同一控制器注册无标题的 `appfilter` alias，目标为原生 `oaf` 路由；沿用 `admin/services` 的登录保护，不注册匿名接口或额外菜单项。
3. 包修订号升为 `7.0-r3`，`scripts/build-full.sh` 的完整包清单检查同步更新。后台 `appfilter`、`kmod-oaf`、过滤规则、特征库及 UCI 配置不变。
4. 首页家长控制卡片继续移除，既有 QuickStart 补丁不变。兼容地址只服务旧书签和旧入口，不恢复首页卡片。

## 验证与发布边界

菜单与路由调整已随 `25.12.6-20261130.1` 于 2026-12-01（北京时间）发布。完整 CI 构建内置 `7.0-r3`；原始镜像新盘安装、原生页面、中文单一菜单、旧地址和匿名保护均验收通过，未使用 APK 覆盖。既有 `25.12.6-20261126.1` Release 与附件不变，现役设备未被修改。

本版为 `25.12.6-20261130.1`。`scripts/check-appfilter-live.py` 已接入完整镜像的隔离启动检查，验证原生页面、旧地址、单一菜单及匿名访问保护；结果见[最终验收](acceptance-20261201.md)。

首次独立旧镜像首启测试 `46436589007` 在旧地址返回 404：该测试只向历史镜像安装 Technitium／ttyd，没有安装本次 OAF 包，菜单检查被误用于旧镜像。已将菜单检查限定为无 `FRESH_LAN_FIXTURE_APKS` 的完整新镜像模式；旧镜像继续执行其原有 DNS／终端检查，新镜像仍必须通过两条入口、单一菜单和匿名访问保护。初次完整构建在产出镜像前取消，修正后重新构建，不能把取消的 run 当作验收通过。

Mac Chrome 已确认：登录后“服务 → 应用过滤”仅出现一次，当前入口和旧地址均打开原生页面，匿名访问仍要求登录；首页无家长控制卡片。只读比较证明应用过滤配置未改变。

## 回滚

源码回滚需还原上述控制器、包修订号和构建预期版本的本次差异，再重建对应镜像。包级部署前保留原 `7.0-r2` APK、对应翻译包及配置备份；回滚恢复匹配的旧包并重新验证原菜单与登录保护。禁止整份恢复旧 `/www` 或其它 LuCI 控制器，以免覆盖连接页和进程页等已有修复。
