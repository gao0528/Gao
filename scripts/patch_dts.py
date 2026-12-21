#!/usr/bin/env python3
"""Patch MT7981 Netis NX30v2 DTS with GPIO23 USB VBUS regulator."""

from pathlib import Path
import sys


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: patch_dts.py path/to/DTS")

    dts_path = Path(sys.argv[1])
    if not dts_path.is_file():
        raise SystemExit(f"DTS file not found: {dts_path}")

    content = dts_path.read_text(encoding="utf-8")

    if "mt7981b-netis-common.dtsi" not in content or '"netis,nx30v2"' not in content:
        raise SystemExit("Unexpected upstream DTS structure; refusing to patch.")

    if "n30pro_usb_vbus:" in content:
        raise SystemExit("DTS already patched with n30pro_usb_vbus.")

    addon = """
/ {
\tn30pro_usb_vbus: regulator-usb-vbus {
\t\tcompatible = "regulator-fixed";
\t\tregulator-name = "n30pro-usb-vbus";
\t\tregulator-min-microvolt = <5000000>;
\t\tregulator-max-microvolt = <5000000>;
\t\tgpio = <&pio 23 GPIO_ACTIVE_HIGH>;
\t\tenable-active-high;
\t\tregulator-boot-on;
\t\tregulator-always-on;
\t};
};

&usb_phy {
\tstatus = "okay";
};

&xhci {
\tstatus = "okay";
\tvbus-supply = <&n30pro_usb_vbus>;
};
"""
    dts_path.write_text(content.rstrip() + "\n" + addon.lstrip(), encoding="utf-8")
    print(f"DTS patch applied: {dts_path}")


if __name__ == "__main__":
    main()
