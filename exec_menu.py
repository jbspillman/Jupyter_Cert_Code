"""
menu_runner.py — Reusable menu-driven step selector.
Drop the run_menu() function and STEPS list into any script.
Steps are just tuples of (label, callable).

exec_logger.py                   # logging setup and helper functions
exec_ssh.py                      # SSH shell-level checks, CLI commands
exec_api.py                      # REST API connection manager
exec_mounts.py                   # NFS mount/unmount helper functions, options dataclass for all the Mount options
exec_syslog.py                   # Helper function to host syslog destination server for event captures
exec_app_config.py               # Helper to return connection credentials for devices, shares, etc
exec_storage_setup.py            # Initiate storage creations for NFS, SMB, etc. to be used with other test suites.
test_allocate.py                 # Provisioning the exports and shares (create/delete exports, shares, users, groups, permissions)
test_nfs.py                      # NFS3/NFS4 protocol tests
test_smb.py                      # SMB2/SMB3 protocol tests
test_security_ontap.py           # Security event tests, ensure they are sent to the specified event collectors
test_security_onefs.py           # Security event tests, ensure they are sent to the specified event collectors
test_benchmark.py                # Capture simple throughput/latency baselines                               
exec_report.py                   # summarize results across all clusters

"""
import sys
import functools
from exec_vendor_select import step_select_vendor_config
from exec_logger import get_logger
from exec_storage_setup import setup_storage_environment

log = get_logger("File_Certification_As_Code", level=1, log_dir="logs", log_file="test.log")
log.blank()    


# ─── ANSI colors ────────────────────────────────────────────────────────────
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

# ────────────────────────────────────────────────────
# ─── THE CALLED STEPS ───────────────────────────────
# ────────────────────────────────────────────────────



# ─── CREATE THE STORAGE TARGETS ──────────────────────────
def step_create_nfs_exports(log):
    print(f"{C.CYAN}  → initializing nfs environment creation...{C.RESET}")
    setup_storage_environment(log, 'create_nfs')

def step_create_smb_shares(log):
    print(f"{C.CYAN}  → initializing smb environment creation...{C.RESET}")
    setup_storage_environment(log, 'create_smb')

# ─── DESTROY THE STORAGE TARGETS ──────────────────────────
def step_destroy_nfs_exports(log):
    print(f"{C.CYAN}  → Running destroy nfs...{C.RESET}")
    setup_storage_environment(log, 'destroy_nfs')

def step_destroy_smb_shares(log):
    print(f"{C.CYAN}  → Running destroy smb...{C.RESET}")
    setup_storage_environment(log, 'destroy_smb')


# ─── TEST SUITES ──────────────────────────
def step_run_nfs_tests(log):
    print(f"{C.CYAN}  → initializing nfs protocol tests...{C.RESET}")
    # your code here

def step_run_smb_tests(log):
    print(f"{C.CYAN}  → initializing smb protocol tests...{C.RESET}")
    # your code here

def step_run_rbac_tests(log):
    print(f"{C.CYAN}  → initializing rbac tests...{C.RESET}")
    # your code here

def step_run_security_tests(log):
    print(f"{C.CYAN}  → initializing security tests...{C.RESET}")
    # your code here


# ─── LOG REPORTS, ARCHIVE DATA  ──────────────────────────
def step_collect_logs(log):
    print(f"{C.CYAN}  → initializing log collections...{C.RESET}")
    # your code here




# ─── (must have function that matches steps, else ERROR ) ──────────────────────────
steps = [
    ("Select vendor targets         ( done )",                            step_select_vendor_config, True),

    ("Create NFS Environment        ( ontap =   0% | onefs =  0% )",      step_create_nfs_exports),
    ("Create SMB Environment        ( ontap = 100% | onefs =  0% )",      step_create_smb_shares),

    ("Run NFS tests                 ( ontap =  50% | onefs =  0% )",      step_run_nfs_tests),
    ("Run SMB tests                 ( ontap =  50% | onefs =  0% )",      step_run_smb_tests),
    ("Run RBAC tests                ( ontap =  50% | onefs =  0% )",      step_run_rbac_tests),
    ("Run Security tests            ( ontap =   0% | onefs =  0% )",      step_run_security_tests),

    ("Collect & Archive logs        ( ontap =   0% | onefs =  0% )",      step_collect_logs),

    ("Destroy NFS Environment       ( ontap =   0% | onefs =  0% )",      step_destroy_nfs_exports),
    ("Destroy SMB Environment       ( ontap = 100% | onefs =  0% )",      step_destroy_smb_shares),

]







# ─── Menu engine ─────────────────────────────────────────────────────────────
def selection_menu(title: str = "Selection Menu") -> None:
    """
    Display an interactive menu and execute selected steps.

    Args:
        steps:  List of (label, callable) tuples.
        title:  Banner title shown at the top of the menu.
    """

    # ─── Step registry ────────────────────────────────────────────────────────────
    #  Format: (display label, callable)


    selected: set[int] = set()

    def _print_menu():
        print(f"\n{C.BOLD}{C.HEADER}{'─' * 52}{C.RESET}")
        print(f"{C.BOLD}{C.HEADER}  {title}{C.RESET}")
        print(f"{C.BOLD}{C.HEADER}{'─' * 52}{C.RESET}")
        for i, step in enumerate(steps, start=1):
            label = step[0]
            immediate = step[2] if len(step) > 2 else False
            if immediate:
                mark = f"{C.CYAN}[→]{C.RESET}"   # visual cue — runs instantly
            elif i in selected:
                mark = f"{C.GREEN}[✓]{C.RESET}"
            else:
                mark = f"{C.DIM}[ ]{C.RESET}"
            print(f"  {mark} {C.BOLD}{i:>2}.{C.RESET} {label}")
        print(f"{C.BOLD}{C.HEADER}{'─' * 52}{C.RESET}")
        print(f"  {C.YELLOW}A{C.RESET}  Select ALL steps")
        print(f"  {C.YELLOW}N{C.RESET}  Select NONE  (clear)")
        print(f"  {C.YELLOW}R{C.RESET}  RUN selected steps")
        print(f"  {C.YELLOW}Q{C.RESET}  Quit")
        print(f"{C.BOLD}{C.HEADER}{'─' * 52}{C.RESET}")

    def _parse_input(raw: str) -> list[int]:
        """
        Accept any mix of single numbers and ranges, e.g. '1 3 5-7'.
        Returns a sorted list of valid 1-based step indices.
        """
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
        return [i for i in sorted(set(indices)) if 1 <= i <= len(steps)]

    while True:
        _print_menu()

        if selected:
            labels = ", ".join(steps[i - 1][0] for i in sorted(selected))
            print(f"\n  {C.DIM}Selected: {labels}{C.RESET}")

        print(f"\n  Enter step number(s) to toggle (e.g. {C.BOLD}1 3 5-7{C.RESET}),")
        print(f"  or a command [{C.YELLOW}A / N / R / Q{C.RESET}]: ", end="")

        try:
            raw = input().strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n{C.YELLOW}  Interrupted — exiting.{C.RESET}")
            sys.exit(0)

        if not raw:
            continue

        cmd = raw.upper()

        if cmd == "Q":
            print(f"{C.YELLOW}  Exiting.{C.RESET}")
            sys.exit(0)

        elif cmd == "A":
            selected = set(range(1, len(steps) + 1))
            print(f"{C.GREEN}  All steps selected.{C.RESET}")

        elif cmd == "N":
            selected.clear()
            print(f"{C.YELLOW}  Selection cleared.{C.RESET}")

        elif cmd == "R":
            if not selected:
                print(f"{C.RED}  No steps selected — nothing to run.{C.RESET}")
                continue

            ordered = sorted(selected)
            print(f"\n{C.BOLD}{C.GREEN}  Running {len(ordered)} step(s)...{C.RESET}\n")

            for idx in ordered:
                step = steps[idx - 1]
                label, func = step[0], step[1]
                print(f"{C.BOLD}{C.CYAN}[{idx}/{len(ordered)}] {label}{C.RESET}")
                try:
                    func(log)
                    print(f"{C.GREEN}  ✓ Done{C.RESET}\n")
                except Exception as exc:
                    print(f"{C.RED}  ✗ FAILED: {exc}{C.RESET}\n")
                    cont = input("  Continue to next step? [y/N]: ").strip().lower()
                    if cont != "y":
                        print(f"{C.RED}  Aborting run.{C.RESET}")
                        break

            print(f"{C.BOLD}{C.GREEN}  Run complete.{C.RESET}")

        else:
            # Treat as step number(s) / range — toggle selection
            toggled = _parse_input(raw)
            if not toggled:
                print(f"{C.RED}  Unrecognised input — try again.{C.RESET}")
                continue
            for i in toggled:
                step = steps[i - 1]
                label, func = step[0], step[1]
                immediate = step[2] if len(step) > 2 else False

                if immediate:
                    # Run right now, don't add to queue
                    print(f"\n{C.BOLD}{C.CYAN}  → {label}{C.RESET}")
                    try:
                        func()
                        print(f"{C.GREEN}  ✓ Done{C.RESET}\n")
                    except Exception as exc:
                        print(f"{C.RED}  ✗ FAILED: {exc}{C.RESET}\n")
                else:
                    if i in selected:
                        selected.discard(i)
                    else:
                        selected.add(i)

