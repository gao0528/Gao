#!/usr/bin/env python3
"""Fail closed: never claim USB fix applied unless specific DTS nodes exist."""
from pathlib import Path
import sys,re
if len(sys.argv)!=3: sys.exit('usage: apply_usb.py SOURCE_DTS TARGET_DTS')
src,dst=map(Path,sys.argv[1:])
if not src.is_file() or not dst.is_file(): sys.exit('USB DTS source or target missing')
s=src.read_text()
checks={
 'GPIO 23':r'\b23\b',
 'VBUS supply':r'vbus-supply',
 'USB host':r'&xhci|&ssusb',
 'USB PHY':r'&u3phy|&usb_phy|&usbphy',
}
for label,pattern in checks.items():
 if not re.search(pattern,s,re.I): sys.exit(f'USB patch validation failed: missing {label}')
if len(s)<2000: sys.exit('USB DTS unusually short; refusing to replace')
dst.write_text(s)
print('USB DTS substituted; static marker validation passed (NOT physical hardware validation).')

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

#!/usr/bin/env python3
import sys
from pathlib import Path
p=Path(sys.argv[1]); edition=sys.argv[2]
images=list(p.glob('*netis_nx30v2*sysupgrade*.itb'))
if len(images)!=1: sys.exit(f'Expected one N30V2 sysupgrade ITB, found {len(images)}: {images}')
if images[0].stat().st_size<1024*1024: sys.exit('Image too small')
manifest=list(p.glob('*netis_nx30v2*.manifest'))
if not manifest: sys.exit('Missing per-device package manifest')
text='\n'.join(m.read_text() for m in manifest)
packages=['luci-app-filemanager','block-mount','kmod-usb-net-rndis']
if edition=='enhanced': packages+=['luci-app-openclash','samba4-server','luci-app-ddnsto','ddnsto']
missing=[name for name in packages if name not in text]
if missing: sys.exit('Missing image manifest packages: '+', '.join(missing))
print('Image and manifest package checks passed; boot/flash safety still UNVERIFIED')
