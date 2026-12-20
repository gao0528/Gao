#!/usr/bin/env python3
# Configure USB host and GPIO23 VBUS based on third-party N30 Pro mapping.
from pathlib import Path
import sys
if len(sys.argv) != 2:
    raise SystemExit('Usage: patch_dts.py path/to/DTS')
p = Path(sys.argv[1])
s = p.read_text()
if '#include "mt7981b-netis-common.dtsi"' not in s or '"netis,nx30v2"' not in s:
    raise SystemExit('Unexpected upstream DTS. Refusing to apply hardware patch.')
if 'n30pro_usb_vbus:' in s:
    raise SystemExit('Already patched')
addon = '''
/ {
    n30pro_usb_vbus: regulator-usb-vbus {
        compatible = "regulator-fixed";
        regulator-name = "n30pro-usb-vbus";
        regulator-min-microvolt = <5000000>;
        regulator-max-microvolt = <5000000>;
        gpio = <&pio 23 GPIO_ACTIVE_HIGH>;
        enable-active-high;
        regulator-boot-on;
        regulator-always-on;
    };
};

&usb_phy {
    status = "okay";
};

&xhci {
    status = "okay";
    vbus-supply = <&n30pro_usb_vbus>;
};
'''
p.write_text(s.rstrip() + '\n' + addon + '\n')
print('DTS patch applied:', p)
