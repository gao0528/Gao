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
