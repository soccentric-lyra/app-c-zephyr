#!/usr/bin/env python3
"""Boot contract check: shared constants in boot_contract.h and prj.conf.

Ported from the old .gitlab-ci.yml boot-contract job so the check runs through
`make contract` (and therefore the `test` stage) instead of inline CI YAML.
"""
from pathlib import Path
import sys

EXPECTED_DEFINES = {
    "APP_SLOT_BASE": 0x0800C000,
    "APP_SLOT_SIZE": 0x000F4000,
    "APP_META_A_ADDR": 0x08008000,
    "APP_META_B_ADDR": 0x08108000,
    "APP_META_VERIFIED_OFFSET": 0x100,
    "APP_META_ACTIVATED_OFFSET": 0x120,
    "APP_META_CONFIRMED_OFFSET": 0x140,
    "APP_META_REJECTED_OFFSET": 0x160,
}
EXPECTED_SETTINGS = {
    "CONFIG_FLASH_LOAD_OFFSET": "0xC000",
    "CONFIG_FLASH_LOAD_SIZE": "0xF4000",
}


def main() -> int:
    header = sys.argv[1] if len(sys.argv) > 1 else "src/boot/boot_contract.h"
    defines = {}
    for line in Path(header).read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[0] == "#define":
            defines[parts[1]] = parts[2]

    for name, want in EXPECTED_DEFINES.items():
        if name not in defines:
            raise SystemExit(f"boot contract: {name} is missing from {header}")
        got = int(defines[name].rstrip("ULul").rstrip("ULul"), 16)
        if got != want:
            raise SystemExit(f"boot contract: {name} is 0x{got:08X}, expected 0x{want:08X}")

    if not Path("prj.conf").exists():
        print("boot contract: shared constants match BOOT (no prj.conf in this repo)")
        return 0

    settings = {}
    for line in Path("prj.conf").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        settings[key.strip()] = value.strip()

    for key, want in EXPECTED_SETTINGS.items():
        got = settings.get(key)
        if got != want:
            raise SystemExit(f"boot contract: {key} is {got!r}, expected {want!r}")

    print("boot contract: devicetree offsets and shared constants match BOOT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
