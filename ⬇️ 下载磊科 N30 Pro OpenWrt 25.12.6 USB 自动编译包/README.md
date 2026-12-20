# 磊科 N30 Pro OpenWrt 25.12.6 USB 网络共享构建项目

本项目采用 **官方 OpenWrt v25.12.6**，目标配置 `mediatek/filogic`、`netis_nx30v2`，追加 USB GPIO23 VBUS、电源 xHCI/PHY DTS 配置，并加入 Android RNDIS/CDC、LuCI 中文界面。

## 使用
1. 在 GitHub 新建空仓库（最好不预置 README）。
2. 解压 ZIP，完整上传压缩包内文件和目录；特别注意隐藏目录 `.github/workflows/`，**不能只上传 ZIP**。
3. 在仓库 `Actions` 中启用并运行 `Build N30 Pro OpenWrt 25.12.6 USB` → `Run workflow`。
4. 成功后到对应运行页面下方 **Artifacts** 下载 `n30pro-openwrt-25.12.6-usb`，解压获取 `sysupgrade.itb`。

## 重要安全限制
- **这是构建工程，不是已构建固件**；我无法在本环境下载 OpenWrt 源码来验证完整编译，因此 GitHub Actions 也可能报错。不要把构建成功等同于刷机安全。
- GPIO23 配置依据第三方 N30 Pro 案例，机器硬件或硬改状况可能不同。请核验实际线路，确认 USB VBUS 电源控制管脚。
- 有的设备身份为 `netcore,n30pro`，`sysupgrade` 分区布局与 `netis,nx30v2` 可能不同。这个项目**没有修补引导程序和分区升级脚本**，不能据文件名直接判断刷入兼容。
- 仅输出 **sysupgrade** 映像，不适用于未知原厂首刷流程。刷入前必须确认当前引导方式，备份 MTD 关键分区、原有配置并准备对应救砖办法。请勿强制跳过设备校验。
- 项目仅针对安卓常见网络共享驱动；未保证 iPhone/iOS USB 共享。

## 配置手机 USB 共享
刷入**已通过设备核验**的固件后，连接支持数据传输的 USB 线，安卓手机启用 USB 网络共享；LuCI → 网络 → 接口 → 添加新接口：`usb_wan`、DHCP 客户端、设备选 `usb0`（或实际出现的 USB 网卡）、防火墙选 `wan`。

## 来源
- 官方源码及编译文档：https://openwrt.org/docs/guide-developer/toolchain/use-buildsystem
- USB 共享文档：https://openwrt.org/docs/guide-user/network/wan/smartphone.usb.tethering
- USB 及 GPIO 参考：https://github.com/aufgh/openwrt
- USB VBUS 社区实机报告：https://github.com/markternu/openwrtnetcoren30pro
