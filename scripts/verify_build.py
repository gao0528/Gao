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
