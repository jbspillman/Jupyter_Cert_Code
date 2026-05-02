"""
step_vendor_select.py — Interactive vendor device selector step.

STATE lives in SELECTED_DEVICES (module-level dict).
It persists across menu calls until the script exits.
Any other step can import and read it:

    from step_vendor_select import SELECTED_DEVICES
"""

from __future__ import annotations
import json
from pathlib import Path
import os
from typing import Any


# ─── ANSI colors (shared with menu_runner) ────────────────────────────────────
class C:
    # ─── Standard colors ───────────────────────────────
    RED         = "\033[91m"
    GREEN       = "\033[92m"
    YELLOW      = "\033[93m"
    BLUE        = "\033[94m"
    MAGENTA     = "\033[95m"   # same as HEADER was
    CYAN        = "\033[96m"
    WHITE       = "\033[97m"

    # ─── Dark/muted variants ───────────────────────────
    DARK_RED    = "\033[31m"
    DARK_GREEN  = "\033[32m"
    DARK_YELLOW = "\033[33m"   # orange-ish on most terminals
    DARK_BLUE   = "\033[34m"
    DARK_MAGENTA= "\033[35m"
    DARK_CYAN   = "\033[36m"
    GRAY        = "\033[37m"

    # ─── Bright combos (bold + color) ──────────────────
    BRIGHT_RED  = "\033[1;91m"
    BRIGHT_GREEN= "\033[1;92m"
    BRIGHT_CYAN = "\033[1;96m"
    BRIGHT_WHITE= "\033[1;97m"

    # ─── Background colors ─────────────────────────────
    BG_RED      = "\033[41m"
    BG_GREEN    = "\033[42m"
    BG_YELLOW   = "\033[43m"
    BG_BLUE     = "\033[44m"
    BG_CYAN     = "\033[46m"

    # ─── Text styles ───────────────────────────────────
    BOLD        = "\033[1m"
    DIM         = "\033[2m"
    ITALIC      = "\033[3m"
    UNDERLINE   = "\033[4m"
    BLINK       = "\033[5m"    # use sparingly — annoying fast
    STRIKE      = "\033[9m"

    # ─── Semantic aliases (easier to read in code) ─────
    HEADER      = "\033[95m"   # magenta
    SUCCESS     = "\033[92m"   # green
    WARNING     = "\033[93m"   # yellow
    ERROR       = "\033[91m"   # red
    INFO        = "\033[96m"   # cyan
    MUTED       = "\033[2m"    # dim

    RESET       = "\033[0m"


# ─── Available device registry ────────────────────────────────────────────────
# Keyed by a short alias used as the selection key.
# Load from JSON if you prefer:  _load_registry("devices.json")
#
# Each entry:
#   vendor    : "onefs" | "ontap" | "vast"
#   hostname  : FQDN or IP
#   version   : platform version under test
#   notes     : freeform string shown in the menu
#

# swap the constant at the top:
# DEVICE_REGISTRY = _load_registry("lab_devices.json")


def _load_registry(path: str) -> dict[str, dict[str, Any]]:
    return json.loads(Path(path).read_text())


# ─── Persistent selected-device state ────────────────────────────────────────
# Dict[alias -> device dict].  Populated by step_select_vendor_config().
# Import this from any other step to read the active targets.
SELECTED_DEVICES: dict[str, dict[str, Any]] = {}


# ─── Vendor color map ─────────────────────────────────────────────────────────
_VENDOR_COLOR = {
    "Dell":   C.BRIGHT_WHITE,
    "NetApp": C.BRIGHT_WHITE,
    "VAST":   C.BRIGHT_WHITE,
}


def _vendor_tag(vendor: str) -> str:
    col = _VENDOR_COLOR.get(vendor, C.DIM)
    return f"{col}{vendor:<8}{C.RESET}"   # pad the plain string first, then wrap in color


def _proto_str(protocols: list[str]) -> str:
    return " ".join(f"{C.DIM}{p.upper()}{C.RESET}" for p in protocols)


def _print_registry(registry: dict, selected: dict) -> None:
    aliases = list(registry.keys())
    print(f"\n{C.BOLD}{C.HEADER}{'─' * 80}{C.RESET}")
    print(f"{C.BOLD}{C.HEADER}  Vendor Device Selection{C.RESET}")
    print(f"{C.BOLD}{C.HEADER}{'─' * 80}{C.RESET}")

    # {'ALIAS':<20}  # {'CLUSTER':<12}   {'MGMT':<32}  {'VERSION':<18}  {'NOTES'}
    #  {'─'*20} {'─'*32}           {'─'*18}         {'─'*12}
    print(f"  {'':>3}  {'':>2}   {'VENDOR':<8} {'VERSION':<18} {'MGMT':<32}  {'NOTES'}")
    print(f"  {'─'*3}  {'─'*2}   {'─'*8} {'─'*18} {'─'*32} {'─'*18}")

    for i, (alias, dev) in enumerate(registry.items(), start=1):
        mark = f"{C.BRIGHT_GREEN}[✓]{C.RESET}" if alias in selected else f"{C.DIM}[ ]{C.RESET}"
        # f"{C.BOLD}{alias:<20}{C.RESET}  "
        # f"{dev['cluster_name']:<12}  "
        vtag = _vendor_tag(dev["vendor"])
        print(
            f"  {mark} {i:>2}.  "
            f"{vtag}  "                        
            f"{dev['version']:<18} "
            f"{dev['device_management']:<32} "
            f"{C.DIM}{dev['notes']}{C.RESET}"
        )

    print(f"{C.BOLD}{C.HEADER}{'─' * 80}{C.RESET}")
    print(f"  {C.YELLOW}A{C.RESET}  Select ALL   "
          f"  {C.YELLOW}N{C.RESET}  Clear ALL   "
          f"  {C.YELLOW}D{C.RESET}  Done / back to main menu")
    print(f"{C.BOLD}{C.HEADER}{'─' * 80}{C.RESET}")


def _print_summary(selected: dict) -> None:
    if not selected:
        print(f"\n  {C.DIM}No devices selected yet.{C.RESET}")
        return
    print(f"\n  {C.BOLD}Currently selected ({len(selected)}):{C.RESET}")
    for alias, dev in selected.items():
        vtag = _vendor_tag(dev["vendor"])
        print(f"    {C.GREEN}✓{C.RESET}  {vtag}  {C.BOLD}{alias:<20}{C.RESET}  {dev['cluster_name']:<12}  {dev['device_management']}")


def _parse_input(raw: str, max_idx: int) -> list[int]:
    """Accept '1 3 5-7' style input, return valid 1-based indices."""
    indices = []
    for token in raw.replace(",", " ").split():
        if "-" in token:
            parts = token.split("-", 1)
            try:
                lo, hi = int(parts[0]), int(parts[1])
                indices.extend(range(lo, hi + 1))
            except ValueError:
                pass
        else:
            try:
                indices.append(int(token))
            except ValueError:
                pass
    return [i for i in sorted(set(indices)) if 1 <= i <= max_idx]


# ─── Public step function ─────────────────────────────────────────────────────
def step_select_vendor_config() -> None:
    """
    Interactive vendor device selector.

    Mutates the module-level SELECTED_DEVICES dict in-place so the
    selection persists across calls for the life of the script.

    Any step can read the current targets via:
        from step_vendor_select import SELECTED_DEVICES
    """
    # registry = DEVICE_REGISTRY          # swap for _load_registry(...) if needed
    lab_cfg_path = os.path.join('app_config', "lab_config.json")
    registry = _load_registry(lab_cfg_path)
    aliases  = list(registry.keys())

    while True:
        _print_registry(registry, SELECTED_DEVICES)
        _print_summary(SELECTED_DEVICES)

        print(f"\n  Toggle by number (e.g. {C.BOLD}1 3 5-7{C.RESET})"
              f" or command [{C.YELLOW}A / N / D{C.RESET}]: ", end="")

        try:
            raw = input().strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{C.YELLOW}  Returning to main menu.{C.RESET}")
            break

        if not raw:
            continue

        cmd = raw.upper()

        if cmd == "D":
            # Done — return to caller (main menu)
            break

        elif cmd == "A":
            SELECTED_DEVICES.update(registry)
            print(f"{C.GREEN}  All {len(registry)} device(s) selected.{C.RESET}")

        elif cmd == "N":
            SELECTED_DEVICES.clear()
            print(f"{C.YELLOW}  Selection cleared.{C.RESET}")

        else:
            toggled = _parse_input(raw, len(aliases))
            if not toggled:
                print(f"{C.RED}  Unrecognised input — enter a number, range, A, N, or D.{C.RESET}")
                continue

            for i in toggled:
                alias = aliases[i - 1]
                if alias in SELECTED_DEVICES:
                    del SELECTED_DEVICES[alias]
                    print(f"  {C.YELLOW}  − Deselected: {alias}{C.RESET}")
                else:
                    SELECTED_DEVICES[alias] = registry[alias]
                    print(f"  {C.GREEN}  + Selected:   {alias}{C.RESET}")

    # ── Summary back to caller ────────────────────────────────────────────────
    if SELECTED_DEVICES:
        print(f"\n{C.BOLD}{C.GREEN}  ✓ Active targets ({len(SELECTED_DEVICES)}):{C.RESET}")
        for alias, dev in SELECTED_DEVICES.items():
            print(f"    {_vendor_tag(dev['vendor'])}  {C.BOLD}{alias}{C.RESET}  {dev['device_management']}  {dev['version']}")
    else:
        print(f"\n{C.YELLOW}  ⚠  No devices selected — other steps may skip or fail.{C.RESET}")

# ─── Standalone test ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    step_select_vendor_config()
    print(f"\nFinal SELECTED_DEVICES keys: {list(SELECTED_DEVICES.keys())}")
