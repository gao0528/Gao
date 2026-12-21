#!/usr/bin/env python3
import pathlib, re, sys
root=pathlib.Path(sys.argv[1])
p=root/'target/linux/mediatek/dts/mt7981b-netcore-n30-pro.dts'
assert p.is_file(), f'Missing N30 Pro DTS: {p}'
s=p.read_text()
checks={
 'device identity': r'netcore,n30-pro',
 'GPIO23': r'gpio\s*=\s*<&pio\s+23\s+GPIO_ACTIVE_HIGH>',
 'USB VBUS regulator': r'regulator-usb-vbus',
 'USB PHY node': r'&usb_phy\s*\{',
 'USB xHCI node': r'&xhci\s*\{',
 'USB VBUS supply link': r'vbus-supply\s*=\s*<&usb_vbus>',
 'MT7531 switch': r'mediatek,mt7531',
}
for label,pattern in checks.items():
    assert re.search(pattern,s),f'DTS missing {label}'
for interface in ('lan1','lan2','lan3','lan4'):
    assert re.search(r'label\s*=\s*"'+interface+r'"',s),f'DTS missing {interface}'
image=(root/'target/linux/mediatek/image/filogic.mk').read_text()
assert 'Device/netcore_n30-pro' in image, 'Missing N30 Pro image definition'
net=(root/'target/linux/mediatek/filogic/base-files/etc/board.d/02_network').read_text()
assert 'netcore,n30-pro' in net, 'Missing network defaults'
print('PASS: N30 Pro DTS USB+switch and device profile static checks.')
print('CAUTION: not a hardware power, PHY mapping, sysupgrade, or FIT/DTB runtime validation.')

#!/usr/bin/env python3
import hashlib,json,pathlib,sys
root=pathlib.Path(sys.argv[1]); edition=sys.argv[2]
out=root/'bin/targets/mediatek/filogic'
images=list(out.glob('*netcore_n30*sysupgrade.itb'))
if len(images)!=1: raise SystemExit(f'Expected exactly one N30 Pro sysupgrade ITB, found {len(images)}: {images}')
image=images[0]
if image.stat().st_size<2_000_000: raise SystemExit('ITB suspiciously small')
if image.read_bytes()[:4] != bytes.fromhex('d00dfeed'): raise SystemExit('ITB does not start with FDT magic')
manifests=list(out.glob('*netcore_n30*.manifest'))
if len(manifests)!=1: raise SystemExit(f'Expected one matching manifest, found {len(manifests)}')
manifest=manifests[0].read_text()
packages=set(line.split()[0] for line in manifest.splitlines() if line.split())
required={'luci','block-mount','kmod-usb-net-rndis','kmod-usb-storage','kmod-fs-ext4','luci-app-filemanager'}
if edition=='enhanced': required|={'luci-app-openclash','samba4-server','luci-app-samba4','ddnsto','luci-app-ddnsto'}
missing=required-packages
if missing: raise SystemExit(f'Not in firmware manifest: {sorted(missing)}')
digest=hashlib.sha256(image.read_bytes()).hexdigest()
(out/'SHA256SUMS').write_text(f'{digest}  {image.name}\n')
report={'status':'STATIC_CANDIDATE_ONLY','edition':edition,'filename':image.name,
 'sha256':digest,'size':image.stat().st_size,'manifest':manifests[0].name,
 'warnings':['No actual DTB extraction / pinmux electrical verification','No U-Boot / FIT partition upgrade verification','No real router boot or LAN/WAN testing']}
(out/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))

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
