[Uploading README.md…]()

# 磊科 N30 Pro OpenWrt 25.12.6 USB/Wi-Fi 增强包

## 上传到 GitHub
1. 解压本 ZIP。把 `.github`、`config`、`scripts`、`README.md` 放到仓库根目录；切勿只上传 ZIP。
2. 进入 **Actions → N30 Pro 25.12.6 USB Enhanced Build → Run workflow**。
3. 选择 `stable`（优先）或 `enhanced`，触发构建。
4. 成功后到对应运行记录底部 **Artifacts** 下载。

## 功能
- 稳定版：官方 OpenWrt v25.12.6；N30V2 USB DTS 替换；USB 手机共享、U 盘挂载及 Extroot 所需包；中文 LuCI 和文件管理器。
- 增强版：以上功能加 OpenClash v0.48.002、Samba4/中文管理界面、DDNSTO。第三方插件和大体积组合可能因依赖、架构或空间限制编译失败。
- Wi-Fi：保留官方 mt76 和默认安全无线行为，不强制改变发射功率或默认无线配置。

## 重要限制
- USB DTS 来自第三方项目 https://github.com/aufgh/openwrt 的 patches/mt7981b-netis-nx30v2.dts；工作流会检查若干静态标记。**不是官方确认的硬件补丁，未做实机验证**。
- DTS 和 DDNSTO 第三方仓库目前从其默认分支获取，有供应链变化风险。长期使用应在验证后将源代码固定到审计过的 Git commit。
- 不会自动进行 Extroot 分区、激活 DDNSTO Token、配置 OpenClash 订阅或修改发射功率。
- **固件编译成功不代表可以刷机**。刷机前核对 `ubus call system board`、`cat /proc/mtd`、U-Boot 类型、分区布局并备份关键分区；不可强制刷机。不要把 H3C NX30 Pro 固件误用于磊科 N30 Pro。
- 工作流检查最终镜像、清单及哈希；尚不能证明 USB 供电改动实际生效，也不能判断路由器启动兼容性。
- Github Actions 产物可能不一定成功产生；第一次运行时请留意 `make defconfig` 中的包名/依赖报错。

## 项目结构
- `.github/workflows/build.yml` 自动构建入口
- `config/stable.config` 基础功能
- `config/enhanced.config` 全功能
- `scripts/apply_usb.py` 检查并替换第三方 DTS
- `scripts/check_config.py` 软件包配置校验
- `scripts/verify_output.py` 输出镜像和已预装包校验

## 严格验证（本版新增）
- `scripts/strict_verify.py` 必须验证源码 DTS 的 GPIO23、固定 VBUS 电源、xHCI 连接与 PHY 状态。
- 检查**实际编译的 DTB** 是否包含必要标记和设备身份。
- `dumpimage -l` 验证 FIT 容器、固件体积合理范围，并确认目标 manifest 软件包。
- 全部通过才会生成 Artifacts；包括镜像、SHA256SUMS、验证 JSON、DTS 和 DTB。
- 严格静态校验**不能确定刷机安全**，也不能证明USB在实机正常工作。
- USB DTS 上游格式若变化，验证会直接失败，必须先核查补丁而不是关闭检查。
