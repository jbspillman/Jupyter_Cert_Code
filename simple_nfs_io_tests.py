"""
simple_nfs_io_test.py

Combined NFS mount configuration and sequential I/O test runner.
Drives large-file and small-file tests directly from MountEntry objects —
no fstab string parsing required.

Usage:
    sudo python3 simple_nfs_io_test.py
"""

import os
import json
import time
import shutil
import socket
import subprocess
from dataclasses import dataclass
from datetime import datetime
from exec_logger import get_logger


hostname         = socket.gethostname()
MOUNT_POINT_BASE = f"/mnt/tmp/{hostname}"
LOG_DIR          = f"{MOUNT_POINT_BASE}/logs"

os.makedirs(LOG_DIR, exist_ok=True)
log = get_logger("nfs-io-test", log_dir=LOG_DIR, datetime_fmt="%Y-%m-%d %H:%M:%S")

# Dividers
equal_80 = '=' * 80
stars_25 = '*' * 25
thick    = '▓' * 80


# ─────────────────────────────────────────────────────────────────────────────
# Mount configuration
# ─────────────────────────────────────────────────────────────────────────────
if hostname == 'mediaserver':
    VENDORS = [
        {
            "vendor": "NetApp ONTAP 9.16.1P1",
            "exports": {
                "v3": "nfs01.lab.home.net:/nfs01_v3",
                "v4": "nfs01.lab.home.net:/nfs01_v4",
            },
            "prefix": "ontap",
        },
        {
            "vendor": "Dell OneFS 9.10",
            "exports": {
                "v3": "zone01.onefs01.lab.home.net:/ifs/zone01/nfs3",
                "v4": "zone01.onefs01.lab.home.net:/ifs/zone01/nfs4",
            },
            "prefix": "onefs",
        },
    ]

else:
    VENDORS = [
        {
            "vendor": "NetApp ONTAP 9.16.1P1",
            "exports": {
                "v3": "nfs-int.lab.home.net:/nfs01_v3",
                "v4": "nfs-int.lab.home.net:/nfs01_v4",
            },
            "prefix": "ontap",
        },
        {
            "vendor": "Dell OneFS 9.10",
            "exports": {
                "v3": "zone01.onefs01.lab.home.net:/ifs/zone01/nfs3",
                "v4": "zone01.onefs01.lab.home.net:/ifs/zone01/nfs4",
            },
            "prefix": "onefs",
        },
    ]




BLOCK_SIZES     = [4096, 8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576]
NCONNECT_VALUES = [1, 4, 8, 16]

# _netdev is fstab-only — invalid as a CLI mount option
_NFS_OPTS    = "rw,{vers},rsize={size},wsize={size},timeo=600,retrans=2,hard,intr,noatime"
_NFS_OPTS_NC = "rw,{vers},rsize={size},wsize={size},timeo=600,retrans=2,hard,intr,noatime,nconnect={nc}"


@dataclass
class MountEntry:
    vendor:     str
    prefix:     str
    export:     str
    mountpoint: str
    options:    str

    # ── Parsed properties — derived directly from structured fields ──────────

    @property
    def nfs_version(self) -> str:
        """Returns '3' or '4.2'"""
        for opt in self.options.split(","):
            if opt.startswith("vers="):
                return opt.split("=")[1]
        return "unknown"

    @property
    def nconnect(self) -> int:
        """Returns nconnect value, or 1 if not set (NFS3)."""
        for opt in self.options.split(","):
            if opt.startswith("nconnect="):
                return int(opt.split("=")[1])
        return 1

    @property
    def block_size_bytes(self) -> int:
        """Returns rsize/wsize in bytes."""
        for opt in self.options.split(","):
            if opt.startswith("rsize="):
                return int(opt.split("=")[1])
        return 0

    @property
    def block_size_kb(self) -> int:
        return self.block_size_bytes // 1024

    # ── Mount command ────────────────────────────────────────────────────────

    @property
    def mount_cmd(self) -> list[str]:
        return ["mount", "-t", "nfs", "-o", self.options, self.export, self.mountpoint]

    @property
    def mount_cmd_str(self) -> str:
        return " ".join(self.mount_cmd)

    # ── Human-readable summary for logs ─────────────────────────────────────

    def summary(self) -> str:
        return (
            f"{self.vendor} | NFS{self.nfs_version} | "
            f"block={self.block_size_kb}K | nconnect={self.nconnect} | "
            f"{self.mountpoint}"
        )


def build_mount_entries() -> list[MountEntry]:
    """Build the full list of MountEntry objects from VENDORS config."""
    entries: list[MountEntry] = []

    for m in VENDORS:
        for ver_key, vers_str in [("v3", "vers=3"), ("v4", "vers=4.2")]:
            export = m["exports"][ver_key]
            tag    = "nfs3" if ver_key == "v3" else "nfs4"
            is_v4  = ver_key == "v4"

            if is_v4:
                for nc in NCONNECT_VALUES:
                    for size in BLOCK_SIZES:
                        size_kb    = size // 1024
                        mountpoint = f"{MOUNT_POINT_BASE}/{m['prefix']}_{tag}_{size_kb:04d}K_nc{nc:02d}"
                        opts       = _NFS_OPTS_NC.format(vers=vers_str, size=size, nc=nc)
                        entries.append(MountEntry(m["vendor"], m["prefix"], export, mountpoint, opts))
            else:
                for size in BLOCK_SIZES:
                    size_kb    = size // 1024
                    mountpoint = f"{MOUNT_POINT_BASE}/{m['prefix']}_{tag}_{size_kb:04d}K"
                    opts       = _NFS_OPTS.format(vers=vers_str, size=size)
                    entries.append(MountEntry(m["vendor"], m["prefix"], export, mountpoint, opts))

    return entries


def find_entry(prefix: str, tag: str, size_kb: int, nc: int | None = None) -> MountEntry | None:
    """Look up a single MountEntry by naming parameters."""
    target = (
        f"{prefix}_{'nfs4' if tag == 'v4' else tag}_{size_kb:04d}K_nc{nc:02d}"
        if nc is not None
        else f"{prefix}_{'nfs3' if tag == 'v3' else tag}_{size_kb:04d}K"
    )
    return next((e for e in build_mount_entries() if e.mountpoint.endswith(target)), None)


# ─────────────────────────────────────────────────────────────────────────────
# Mount / unmount helpers
# ─────────────────────────────────────────────────────────────────────────────

def is_mounted(path: str) -> bool:
    """Return True if path is currently an active NFS mount."""
    result = subprocess.run(
        ["findmnt", "-t", "nfs,nfs4", "--output", "TARGET", "--json"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"findmnt failed: {result.stderr}")
    data = json.loads(result.stdout)
    return any(path in fs["target"] for fs in data.get("filesystems", []))


def mount_entry(entry: MountEntry) -> bool:
    """Create the mount directory and execute the mount command."""
    os.makedirs(entry.mountpoint, exist_ok=True)
    result = subprocess.run(entry.mount_cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"mount failed: {result.stderr.strip()}")
    log.info(f"MOUNT:  {entry.mount_cmd_str}")
    return True


def unmount_entry(entry: MountEntry) -> bool:
    """Unmount the given entry's mountpoint."""
    result = subprocess.run(["umount", "-fv", entry.mountpoint], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"umount failed: {result.stderr.strip()}")
    log.info(f"UNMOUNT: {entry.mountpoint}")
    return True


# ─────────────────────────────────────────────────────────────────────────────
# I/O tests
# ─────────────────────────────────────────────────────────────────────────────

def large_file_test(entry: MountEntry, test_folder: str, timestamp: str, size_mb: int):
    """Sequential write + read of a single large file."""
    test_name = "large_sequential_io"
    log.info(equal_80)
    log.info(f"TEST:        NFS Large File Sequential I/O — {size_mb}MB")
    log.info(f"MOUNT:       {entry.summary()}")
    log.info(equal_80)

    os.makedirs(test_folder, exist_ok=True)
    test_file  = os.path.join(test_folder, f"{timestamp}.bin")
    chunk_size = 1024 * 1024
    write_mbps = read_mbps = 0.0

    # Phase 1 — Write
    log.step(f"> Phase 1: Sequential WRITE ({size_mb}MB)")
    start = time.time()
    try:
        with open(test_file, "wb") as f:
            for i in range(size_mb):
                f.write(os.urandom(chunk_size))
                if (i + 1) % 100 == 0:
                    rate = (i + 1) / (time.time() - start)
                    log.info(f"  Progress: {i+1}/{size_mb}MB ({rate:.1f} MB/s)")
        write_time = time.time() - start
        write_mbps = size_mb / write_time
        log.step(f"✓ Phase 1: {size_mb}MB in {write_time:.2f}s ({write_mbps:.2f} MB/s)")
    except OSError as exc:
        log.error(f"✗ Phase 1: Write failed — {exc}")

    # Phase 2 — Read
    log.step(f"> Phase 2: Sequential READ ({size_mb}MB)")
    start = time.time()
    try:
        with open(test_file, "rb") as f:
            while f.read(chunk_size):
                pass
        read_time = time.time() - start
        read_mbps = size_mb / read_time
        log.step(f"✓ Phase 2: {size_mb}MB in {read_time:.2f}s ({read_mbps:.2f} MB/s)")
    except OSError as exc:
        log.error(f"✗ Phase 2: Read failed — {exc}")

    log.info(f"RESULT: {test_name} | {size_mb}MB | Write: {write_mbps:.2f} MB/s | Read: {read_mbps:.2f} MB/s")


def small_file_test(entry: MountEntry, test_folder: str, timestamp: str, num_files: int):
    """Create, read, and delete N small files."""
    test_name = "small_file_performance"
    log.info(equal_80)
    log.info(f"TEST:        NFS Small File Performance — {num_files} files")
    log.info(f"MOUNT:       {entry.summary()}")
    log.info(equal_80)

    os.makedirs(test_folder, exist_ok=True)
    create_rate = read_rate = delete_rate = 0.0
    files_created = 0

    # Phase 1 — Create
    log.step(f"Phase 1: Creating {num_files} files")
    start = time.time()
    try:
        for i in range(num_files):
            with open(os.path.join(test_folder, f"small_{i:04d}.bin"), "w") as f:
                f.write(str(i))
            files_created += 1
            if (i + 1) % 1000 == 0:
                log.info(f"  Progress: {i+1}/{num_files} ({(i+1)/(time.time()-start):.0f} files/s)")
        create_rate = files_created / (time.time() - start)
        log.step(f"✓ Created {files_created}/{num_files} files ({create_rate:.0f} ops/s)")
    except OSError as exc:
        log.error(f"✗ Phase 1: Write failed at file {files_created} — {exc}")

    if files_created == 0:
        log.error(f"✗ Phase 1 produced no files — skipping Phase 2 and 3")
        return

    # Phase 2 — Read (only files we know were created)
    log.step(f"Phase 2: Reading {files_created} files")
    start = time.time()
    try:
        for i in range(files_created):
            with open(os.path.join(test_folder, f"small_{i:04d}.bin"), "r") as f:
                _ = f.read()
            if (i + 1) % 1000 == 0:
                log.info(f"  Progress: {i+1}/{files_created} ({(i+1)/(time.time()-start):.0f} files/s)")
        read_rate = files_created / (time.time() - start)
        log.step(f"✓ Read {files_created} files ({read_rate:.0f} ops/s)")
    except OSError as exc:
        log.error(f"✗ Phase 2: Read failed — {exc}")

    # Phase 3 — Delete
    log.step(f"Phase 3: Deleting {files_created} files")
    start = time.time()
    try:
        for i in range(files_created):
            fp = os.path.join(test_folder, f"small_{i:04d}.bin")
            if os.path.exists(fp):
                os.remove(fp)
            if (i + 1) % 1000 == 0:
                log.info(f"  Progress: {i+1}/{files_created} ({(i+1)/(time.time()-start):.0f} files/s)")
        delete_rate = files_created / (time.time() - start)
        log.step(f"✓ Deleted {files_created} files ({delete_rate:.0f} ops/s)")
    except OSError as exc:
        log.error(f"✗ Phase 3: Delete failed — {exc}")

    log.info(f"RESULT: {test_name} | {files_created} files | Create: {create_rate:.0f} | Read: {read_rate:.0f} | Delete: {delete_rate:.0f} ops/s")


# ─────────────────────────────────────────────────────────────────────────────
# Test orchestration
# ─────────────────────────────────────────────────────────────────────────────

# Workload matrix — (num_files, size_mb) pairs run against every mount
WORKLOADS = [
    (1000, 32),
    (500,  64),
    (100,  128),
]


def run_tests(entries: list[MountEntry]):
    """
    For each MountEntry × workload combination:
      1. Mount (if not already mounted)
      2. Run large-file + small-file tests
      3. Clean up test data
      4. Unmount
    """
    for entry in entries:
        log.info(thick)
        log.info(f"ENTRY: {entry.summary()}")
        log.info(thick)

        for num_files, size_mb in WORKLOADS:
            log.info(stars_25)
            log.info(f"  vendor:    {entry.vendor}")
            log.info(f"  mount:     {entry.mountpoint}")
            log.info(f"  export:    {entry.export}")
            log.info(f"  version:   NFS{entry.nfs_version}")
            log.info(f"  nconnect:  {entry.nconnect}")
            log.info(f"  block:     {entry.block_size_kb}K")
            log.info(f"  size_mb:   {size_mb}")
            log.info(f"  num_files: {num_files}")
            log.info(stars_25)

            # Mount if needed
            try:
                if not is_mounted(entry.mountpoint):
                    mount_entry(entry)
                if not is_mounted(entry.mountpoint):
                    log.error(f"Mount verification failed — skipping: {entry.mountpoint}")
                    continue
            except RuntimeError as exc:
                log.error(f"Mount error — skipping: {exc}")
                continue

            # Run tests
            timestamp       = datetime.now().strftime("%Y%m%d_%H%M%S")
            test_root       = os.path.join(entry.mountpoint, "nfs_test", timestamp)
            folder_large    = os.path.join(test_root, "large_files")
            folder_small    = os.path.join(test_root, "small_files")

            os.makedirs(folder_large, exist_ok=True)
            os.makedirs(folder_small, exist_ok=True)

            large_file_test(entry, folder_large, timestamp, size_mb)
            small_file_test(entry, folder_small, timestamp, num_files)

            # Clean up test data on the mount before unmounting
            if os.path.isdir(test_root):
                shutil.rmtree(test_root, ignore_errors=True)

            # Unmount
            try:
                if is_mounted(entry.mountpoint):
                    unmount_entry(entry)
            except RuntimeError as exc:
                log.error(f"Unmount error: {exc}")

            log.blank()


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    entries = build_mount_entries()
    log.info(f"Built {len(entries)} mount entries across {len(VENDORS)} vendors.")

    while True:
        run_tests(entries)
        log.warning("Iteration complete — sleeping 60s (Ctrl+C to exit)")
        time.sleep(60)