# 磊科 N30 Pro OpenWrt 25.12.6 USB 网络共享构建项目

基于官方 OpenWrt `v25.12.6`（`mediatek/filogic` / `netis_nx30v2`）的 GitHub Actions 在线编译工程，包含双轮 DTS 校验、网口/DSA/`board.d` 审计以及产物复核脚本[cite: 1, 2, 3, 4]。

## 使用步骤
1. 在 GitHub 新建仓库并完整上传本目录（必须保留 `.github/workflows/build.yml`）[cite: 1, 2]。
2. 打开 `Actions` → `Build N30 Pro OpenWrt 25.12.6 USB` → `Run workflow`，可按需设置 `jobs` 与 `strict_ports`[cite: 1, 2]。
3. 构建完成后下载 `n30pro-openwrt-25.12.6-usb`，先查看 `port-report.txt` 与 `verify-report.txt`，再用 `sha256sum -c artifact-sha256.txt` 校验 `sysupgrade.itb`[cite: 1, 2]。

## 安全提示
- 构建成功与校验通过均不等同于实机刷机安全；GPIO23 VBUS 为第三方映射，实机需核验硬件与分区布局[cite: 1, 4]。
- 刷机前请确认 U-Boot/救砖方案并备份 MTD 分区，勿强制跳过校验[cite: 1]。
