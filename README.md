# N30 Pro Deep Research GitHub Actions 自动编译计划

**此包仅供 CI 编译研究，不是可直接刷机的固件。不要 `sysupgrade -F`。**

本版修正了旧版最大缺陷：不再认为 Netis NX30V2 官方三 LAN 模板天然适合 Netcore N30 Pro，也不再仅对官方 DTS 追加 USB GPIO23 就发布。

## 源码与大佬方案
- 官方版本：OpenWrt v25.12.7
- 实际使用的设备适配：liuyi-htu `f8be85f26ce88f435389a112d9196a8159503ff2`
- 核对依据：SamZong233、markternu 针对 GPIO23 USB 供电、四 LAN、WAN 与 FIT/UBI 升级的问题记录
- 呼啦大棒的 mt_wifi 属于不同内核/源码路线，**没有与本版官方 mt76 混编**。
- OpenClash v0.48.002；DDNSTO 引入对应上游源码（尚未固定 DDNSTO 具体提交）。

**重要设备身份差异**：`netcore,n30-pro`、`netcore,n30pro`、`netis,nx30v2` 不是可以随意互换的字符串。liuyi 补丁创建 `Device/netcore_n30-pro` 并将镜像命名为 `sysupgrade.bin`，不应假设是 `.itb`。升级目标和 U-Boot 的 FIT/UBI 分区是否匹配依然未确认。

## 上传运行
1. 解压 ZIP，将 `.github`、`scripts`、`config` 和 `README.md` 传到 `gao0528/gao` 根目录。
2. 删除旧版 `.github/workflows/build.yml` 以免混用旧工作流。
3. Actions 中选择 `Netcore N30 Pro Research Build`，点击 Run workflow。
4. 先选择 `stable`，再选择 `enhanced` 测试完整软件包。
5. 发生编译错误，查看失败步骤；正常通过会提供文件、软件包清单、SHA256 和 `VALIDATION.json`。

## CI 检查能力
- 源码固定标签 / 板卡补丁固定提交；DTS 中 GPIO23 USB VBUS、xHCI、USB PHY、MT7531、LAN1~4、独立 WAN、UBI 分区；`make defconfig` 中必需选项；最终软件包列表及 SHA256。
- 路由器实际 USB 供电、PHY/LAN 端口实测、FIT/UBI sysupgrade 写入目标、工厂分区兼容性等均**未验证**。报告始终 `flash_ready: false`。

*注意：该工程尚未运行完整 GitHub Actions 和实机刷机，不保证首轮编译成功。*
