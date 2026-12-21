#!/usr/bin/env python3
from pathlib import Path
import re,sys
root=Path(sys.argv[1]); p=root/'target/linux/mediatek/dts/mt7981b-netcore-n30-pro.dts'
if not p.exists():raise SystemExit('Missing Netcore DTS')
s=p.read_text()
checks={
'identity':'netcore,n30-pro' in s,
'GPIO23':bool(re.search(r'gpio\s*=\s*<&pio\s+23\s+GPIO_ACTIVE_HIGH>',s)),
'USB5V':'regulator-min-microvolt = <5000000>' in s,
'vbus_binding':bool(re.search(r'vbus-supply\s*=\s*<&usb_vbus>',s)),
'USBphy':'&usb_phy' in s,
'MT7531':'mediatek,mt7531' in s,
'LAN1-LAN4':all(re.search(r'label\s*=\s*"lan'+str(n)+'"',s) for n in range(1,5)),
'WAN':'gmac1:' in s,
'UBI':'"ubi"' in s,
'image-target':'TARGET_DEVICES += netcore_n30-pro' in (root/'target/linux/mediatek/image/filogic.mk').read_text(),
'network-default':'netcore,n30-pro' in (root/'target/linux/mediatek/filogic/base-files/etc/board.d/02_network').read_text(),
}
for k,v in checks.items():print(('PASS' if v else 'FAIL'),k)
if not all(checks.values()):raise SystemExit('Stopping: source adaptation incomplete')
print('Source only checked. HW and sysupgrade are NOT validated.')

#!/usr/bin/env python3
from pathlib import Path
import sys, hashlib, shutil, json, subprocess
root=Path(sys.argv[1]); profile=sys.argv[2]
out=root/'bin/targets/mediatek/filogic'
images=list(out.glob('*netcore_n30-pro*sysupgrade.bin'))
if len(images)!=1: raise SystemExit(f'Expected ONE correct profile sysupgrade.itb, found {len(images)}')
image=images[0]
if image.stat().st_size<4_000_000: raise SystemExit('Image suspiciously small')
# FIT structural preflight; not a boot test, not a guarantee of partition safety.
# sysupgrade.bin is not guaranteed to be a FIT image; do not use dumpimage here
manifests=list(out.glob('*netcore_n30-pro.manifest'))
if len(manifests)!=1: raise SystemExit('Missing exact profile manifest')
manifest=manifests[0]
txt=manifest.read_text()
basic=['kmod-usb-net-rndis','kmod-usb-net-cdc-ether','kmod-usb-storage','block-mount','luci-app-filemanager']
extra=['luci-app-openclash','samba4-server','luci-app-samba4','ddnsto','luci-app-ddnsto']
missing=[name for name in basic+(extra if profile=='enhanced' else []) if not any(line.split(' ')[0]==name for line in txt.splitlines())]
if missing: raise SystemExit('Manifest missing: '+', '.join(missing))
# Binding of the exact USB DTB into the FIT has NOT been proven by this script.
# Mark the result clearly as a test candidate instead of ready-to-flash.
dest=Path('release'); dest.mkdir(exist_ok=True)
shutil.copy2(image,dest/image.name); shutil.copy2(manifest,dest/manifest.name)
sha=hashlib.sha256(image.read_bytes()).hexdigest()
(dest/'SHA256SUMS').write_text(sha+'  '+image.name+'\n')
report={'profile':profile,'source_tag':'v25.12.7','device_profile':'netcore_n30-pro', 'sha256':sha,'size_bytes':image.stat().st_size,'image_structure':'not_verified','manifest_required_packages':'pass','usb_source_patch':'adapted with pinned board reference','final_dtb_usb_fix':'NOT_TESTED','lan_phy_mapping':'NOT_TESTED','sysupgrade_partition_compatibility':'NOT_TESTED','hardware':'NOT_TESTED','flash_ready':False}
(dest/'VALIDATION.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(report,indent=2,ensure_ascii=False))

#!/usr/bin/env python3
from pathlib import Path
import sys
config=Path(sys.argv[1]).read_text()
profile=sys.argv[2]
common=['TARGET_mediatek_filogic_DEVICE_netcore_n30-pro','PACKAGE_luci','PACKAGE_kmod-usb-net-rndis', 'PACKAGE_kmod-usb-net-cdc-ether','PACKAGE_kmod-usb-storage','PACKAGE_block-mount','PACKAGE_kmod-fs-ext4','PACKAGE_luci-app-filemanager']
extra=['PACKAGE_luci-app-openclash','PACKAGE_samba4-server','PACKAGE_luci-app-samba4','PACKAGE_ddnsto','PACKAGE_luci-app-ddnsto','PACKAGE_kmod-nft-tproxy','PACKAGE_kmod-tun']
items=common+(extra if profile=='enhanced' else [])
missing=[x for x in items if 'CONFIG_'+x+'=y' not in config]
if missing: raise SystemExit('CONFIG FAIL, unresolved packages: '+', '.join(missing))
print('Required .config selections resolved:',len(items))
