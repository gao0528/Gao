#!/usr/bin/env python3
"""Fail-closed build verification: source DTS, compiled DTB, image and packages.
Never claims hardware flashing or operational compatibility.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path


def fail(message):
    raise RuntimeError(message)


def check(condition, message):
    if not condition:
        fail(message)


def run(*cmd):
    result = subprocess.run(cmd, text=True, capture_output=True)
    check(result.returncode == 0, f'{cmd[0]} failed: {result.stderr[-1500:]}')
    return result.stdout



def scrub_comments(text):
    text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
    return re.sub(r'//[^\n]*', '', text)


def named_block(text, marker):
    hit = re.search(marker + r'\s*\{', text)
    check(hit is not None, f'DTS node missing: {marker}')
    pos = hit.end()
    depth = 1
    while pos < len(text) and depth:
        if text[pos] == '{': depth += 1
        elif text[pos] == '}': depth -= 1
        pos += 1
    check(depth == 0, f'Unbalanced DTS node: {marker}')
    return text[hit.end():pos-1]


def validate_sources(dts):
    text = scrub_comments(dts.read_text())
    regulator = named_block(text, r'(?:regulator-usb-vbus|usb-vbus|usb_vbus)(?:[^\s{}]*)')
    check('regulator-fixed' in regulator, 'USB VBUS node is not a fixed regulator')
    check(re.search(r'gpio[s]?\s*=\s*<[^;]*\b23\b', regulator), 'USB VBUS is not tied to GPIO23')
    check('regulator-always-on' in regulator or 'regulator-boot-on' in regulator, 'USB VBUS regulator has no boot/always-on assertion')
    xhci = named_block(text, r'&xhci')
    check(re.search(r'status\s*=\s*"okay"\s*;', xhci), 'xHCI not enabled')
    check(re.search(r'vbus-supply\s*=\s*<[^>]+>\s*;', xhci), 'xHCI not wired to VBUS regulator')
    phy_match = re.search(r'&(usb_phy|u3phy|usbphy)\s*\{', text)
    check(phy_match is not None, 'USB PHY node is missing')
    phy = named_block(text, r'&' + phy_match.group(1))
    check(re.search(r'status\s*=\s*"okay"\s*;', phy), 'USB PHY not enabled')
    return {'source_compatible': re.search(r'compatible\s*=\s*"netis,nx30v2"', text) is not None}


def find_dtb(build):
    matches = [p for p in build.glob('build_dir/**/*nx30v2*.dtb') if p.stat().st_size > 1000]
    check(len(matches) >= 1, 'Compiled netis nx30v2 DTB not found')
    checksum = {hashlib.sha256(p.read_bytes()).hexdigest() for p in matches}
    check(len(checksum) == 1, 'Multiple different compiled NX30V2 DTB files found')
    return matches[0]


def verify(build, edition, out):
    check(edition in ('stable', 'enhanced'), 'Invalid edition')
    source = build / 'target/linux/mediatek/dts/mt7981b-netis-nx30v2.dts'
    check(source.is_file(), 'Target source DTS missing')
    validate_sources(source)
    dtb = find_dtb(build)
    dtb_disassembly = run('dtc', '-I', 'dtb', '-O', 'dts', str(dtb))
    text = scrub_comments(dtb_disassembly)
    check('vbus-supply' in text, 'Compiled DTB does not contain vbus-supply')
    check('regulator-fixed' in text, 'Compiled DTB lacks fixed regulator')
    check(re.search(r'compatible\s*=\s*"netis,nx30v2"', text) is not None, 'Compiled DTB device incompatible: expected netis,nx30v2')
    check(re.search(r'gpio[s]?\s*=\s*<[^;]*0x17\b', text) is not None, 'Compiled DTB lacks GPIO 23 reference')
    target = build / 'bin/targets/mediatek/filogic'
    check(target.is_dir(), 'Build output directory missing')
    images = list(target.glob('*netis_nx30v2*sysupgrade*.itb'))
    check(len(images) == 1, f'Expected exactly 1 sysupgrade ITB, found {len(images)}')
    image = images[0]
    check(1024*1024 < image.stat().st_size < 128*1024*1024, 'Suspicious ITB image size; not safe to publish')
    fit_listing = run('dumpimage', '-l', str(image))
    check('Image' in fit_listing or 'FIT' in fit_listing, 'dumpimage did not recognize the FIT image')
    manifests = list(target.glob('*netis_nx30v2*.manifest'))
    check(len(manifests) >= 1, 'Package manifest missing')
    pkg = '\n'.join(f.read_text() for f in manifests)
    required = ['luci-app-filemanager', 'luci-i18n-filemanager-zh-cn', 'block-mount',
                'kmod-usb-net-rndis', 'kmod-usb-storage', 'kmod-fs-ext4']
    if edition == 'enhanced':
        required += ['luci-app-openclash', 'samba4-server', 'luci-app-samba4',
                     'luci-i18n-samba4-zh-cn', 'ddnsto', 'luci-app-ddnsto']
    missing = [name for name in required if not re.search(r'^' + re.escape(name) + r'\s', pkg, re.M)]
    check(not missing, 'Packages missing in final manifest: ' + ', '.join(missing))
    out.mkdir(parents=True, exist_ok=True)
    shutil_copy = __import__('shutil').copy2
    moved = []
    for f in images + manifests:
        dest = out / f.name
        shutil_copy(f, dest)
        moved.append(dest)
    shutil_copy(source, out/'patched-device-tree.dts')
    shutil_copy(dtb, out/'compiled-device-tree.dtb')
    moved += [out/'patched-device-tree.dts', out/'compiled-device-tree.dtb']
    report = {'release': 'OpenWrt v25.12.6', 'edition': edition,
              'device_identity': 'netis,nx30v2', 'source_dts': str(source),
              'compiled_dtb': str(dtb), 'image':image.name, 'image_bytes': image.stat().st_size,
              'image_sha256': hashlib.sha256(image.read_bytes()).hexdigest(),
              'dtb_sha256': hashlib.sha256(dtb.read_bytes()).hexdigest(),
              'packages_checked': required,
              'checks': ['source DTS', 'compiled DTB', 'FIT recognized', 'size range', 'package manifest'],
              'NOT_VERIFIED': ['GPIO electrical polarity on actual hardware', 'board-specific U-Boot partition layout',
                               'flash safety', 'boot', 'USB power and enumeration', 'Wi-Fi runtime performance',
                               'real-world OpenClash/DDNSTO operation', 'filesystem and extroot runtime']}
    (out/'verification-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    with (out/'SHA256SUMS').open('w') as checksum:
        for f in sorted(moved):
            checksum.write(hashlib.sha256(f.read_bytes()).hexdigest() + '  ' + f.name + '\n')
    print('STATIC BUILD VALIDATION PASSED. FLASH SAFETY AND REAL HARDWARE NOT VERIFIED.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('buildroot', type=Path)
    parser.add_argument('edition', choices=['stable','enhanced'])
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try: verify(args.buildroot, args.edition, args.output)
    except Exception as error:
        print('STRICT VERIFICATION FAILED:', error, file=sys.stderr)
        sys.exit(2)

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
