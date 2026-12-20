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
