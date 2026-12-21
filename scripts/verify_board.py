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
