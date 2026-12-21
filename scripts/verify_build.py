#!/usr/bin/env python3
"""Repeated post-build verification for N30 Pro OpenWrt artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys


REQUIRED_CONFIG_LINES = [
    "CONFIG_TARGET_mediatek_filogic_DEVICE_netis_nx30v2=y",
    "CONFIG_PACKAGE_luci=y",
    "CONFIG_PACKAGE_luci-i18n-base-zh-cn=y",
    "CONFIG_PACKAGE_kmod-usb3=y",
    "CONFIG_PACKAGE_kmod-usb-net-rndis=y",
    "CONFIG_PACKAGE_kmod-usb-net-cdc-ether=y",
    "CONFIG_PACKAGE_kmod-usb-net-cdc-ncm=y",
]

REQUIRED_MANIFEST_TOKENS = [
    "luci",
    "kmod-usb-net-rndis",
    "kmod-usb-net-cdc-ether",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--openwrt-dir", required=True)
    parser.add_argument("--report-out", required=True)
    args = parser.parse_args()

    root = Path(args.openwrt_dir)
    out_dir = root / "bin/targets/mediatek/filogic"
    config_path = root / ".config"
    dts_path = root / "target/linux/mediatek/dts/mt7981b-netis-nx30v2.dts"

    errors: list[str] = []
    lines: list[str] = []

    images = sorted(out_dir.glob("*netis_nx30v2*sysupgrade.itb"))
    manifests = sorted(out_dir.glob("*netis_nx30v2*.manifest"))

    if not images:
        errors.append("Missing *netis_nx30v2*sysupgrade.itb")
    else:
        for img in images:
            size = img.stat().st_size
            lines.append(f"IMAGE: {img.name} ({size} bytes)")
            if size <= 0:
                errors.append(f"Empty image: {img}")

    if not manifests:
        errors.append("Missing *netis_nx30v2*.manifest")
    else:
        manifest_text = "\n".join(m.read_text(encoding="utf-8", errors="replace") for m in manifests)
        for token in REQUIRED_MANIFEST_TOKENS:
            present = token in manifest_text
            lines.append(f"MANIFEST {token}: {'OK' if present else 'MISSING'}")
            if not present:
                errors.append(f"Manifest missing package token: {token}")

    if not config_path.is_file():
        errors.append("Missing .config")
    else:
        cfg_lines = set(config_path.read_text(encoding="utf-8", errors="replace").splitlines())
        for req in REQUIRED_CONFIG_LINES:
            present = req in cfg_lines
            lines.append(f"CONFIG {req}: {'OK' if present else 'MISSING'}")
            if not present:
                errors.append(f"Config missing line: {req}")

    if not dts_path.is_file():
        errors.append("Missing patched DTS")
    else:
        dts_text = dts_path.read_text(encoding="utf-8", errors="replace")
        has_vbus = "n30pro_usb_vbus:" in dts_text
        lines.append(f"DTS n30pro_usb_vbus: {'OK' if has_vbus else 'MISSING'}")
        if not has_vbus:
            errors.append("DTS missing n30pro_usb_vbus marker")

    report_path = Path(args.report_out)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines + (["ERRORS:"] + errors if errors else ["STATUS: PASS"])) + "\n", encoding="utf-8")

    print(report_path.read_text(encoding="utf-8"))
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
