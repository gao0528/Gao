#!/usr/bin/env python3
import pathlib,sys
p=pathlib.Path(sys.argv[1]); edition=sys.argv[2]; s=p.read_text()
required=['CONFIG_TARGET_mediatek=y','CONFIG_TARGET_mediatek_filogic=y',
 'CONFIG_TARGET_mediatek_filogic_DEVICE_netcore_n30-pro=y',
 'CONFIG_PACKAGE_luci=y','CONFIG_PACKAGE_block-mount=y',
 'CONFIG_PACKAGE_kmod-usb-net-rndis=y','CONFIG_PACKAGE_kmod-usb-net-cdc-ether=y',
 'CONFIG_PACKAGE_kmod-usb-storage=y','CONFIG_PACKAGE_kmod-fs-ext4=y',
 'CONFIG_PACKAGE_luci-app-filemanager=y']
if edition == 'enhanced':
 required+=['CONFIG_PACKAGE_luci-app-openclash=y','CONFIG_PACKAGE_samba4-server=y',
 'CONFIG_PACKAGE_luci-app-samba4=y','CONFIG_PACKAGE_ddnsto=y',
 'CONFIG_PACKAGE_luci-app-ddnsto=y','CONFIG_PACKAGE_kmod-tun=y',
 'CONFIG_PACKAGE_kmod-nft-tproxy=y']
missing=[x for x in required if x not in s.splitlines()]
if missing:
 print('ERROR: make defconfig rejected or removed:',*missing,sep='\n  ',file=sys.stderr);sys.exit(1)
print('PASS verified target and required package selections:',edition)
