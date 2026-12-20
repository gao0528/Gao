#!/usr/bin/env python3
import sys
from pathlib import Path
cfg=Path(sys.argv[1]).read_text()
edition=sys.argv[2]
required=['CONFIG_TARGET_DEVICE_mediatek_filogic_DEVICE_netis_nx30v2=y','CONFIG_PACKAGE_luci-app-filemanager=y','CONFIG_PACKAGE_block-mount=y','CONFIG_PACKAGE_kmod-usb-net-rndis=y','CONFIG_PACKAGE_kmod-usb-storage=y']
if edition=='enhanced': required+=['CONFIG_PACKAGE_luci-app-openclash=y','CONFIG_PACKAGE_luci-app-samba4=y','CONFIG_PACKAGE_ddnsto=y','CONFIG_PACKAGE_luci-app-ddnsto=y']
missing=[x for x in required if x not in cfg]
if missing: sys.exit('Configuration has missing or deselected packages:\n'+'\n'.join(missing))
print('Build configuration selected-package checks passed')
