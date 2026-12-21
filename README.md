# 磊科 Netcore N30 Pro GitHub Actions 构建工程 v3

## 修复了什么
本包确实包含此前缺失的三个验证脚本，且工作流首先检查它们是否位于**仓库根目录**。
- `scripts/verify_board.py`
- `scripts/verify_config.py`
- `scripts/verify_build.py`

## 上传要求
解压 ZIP 后，将 `.github`、`scripts`、`config` 文件夹和 `README.md` 直接上传至仓库根目录。
千万不要只上传 ZIP，也不要放进同名的上一级文件夹。
工作流路径是 `.github/workflows/n30pro.yml`。如原有同名工作流请更新该文件；建议删除旧的 `.github/workflows/build.yml` 避免混乱。

仓库：https://github.com/gao0528/Gao
Actions：https://github.com/gao0528/Gao/actions

进入 Actions -> N30 Pro 25.12.7 Verified Build (v3) -> Run workflow；先选 stable，成功后再试 enhanced。

## 固件来源及风险
OpenWrt 官方 25.12.7 源码 + liuyi-htu N30 Pro 适配脚本。该补丁面向 ImmortalWrt，跨项目兼容性未经完整验证，失败即中止，不应绕过。
增强包集成 OpenClash v0.48.002、Samba4、DDNSTO。第三方软件包也未经本工作流的全量编译验证。
验证脚本只做源码/配置/固件头部/manifest 的静态检查，**不验证最终 FIT 内 DTB、物理 USB 电压、网口物理映射、引导分区或 sysupgrade 安全性**。
ZIP 不是固件，不可刷机。构建出的产物名称有 UNTESTED 标签，还须实际核对当前板卡启动器、分区和 sysupgrade 路径。
如果 N30 Pro 使用了不同 NAND 布局，禁止强制刷机。请备份并准备恢复手段。
