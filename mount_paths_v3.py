import os
import socket
import subprocess
from dataclasses import dataclass, field

hostname = socket.gethostname()


@dataclass
class MountEntry:
    export:     str
    mountpoint: str
    options:    str

    @property
    def mount_cmd(self) -> list[str]:
        return ["mount", "-t", "nfs", "-o", self.options, self.export, self.mountpoint]

    @property
    def mount_cmd_str(self) -> str:
        return " ".join(self.mount_cmd)


def build_mount_entries() -> list[MountEntry]:
    """Build the full list of NFS MountEntry objects from vendor config."""
    block_sizes     = [4096, 8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576]
    nconnect_values = [1, 4, 8, 16]
    mount_point_base = f"/mnt/tmp/{hostname}"

    vendors = [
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

    # _netdev is fstab-only; omit from CLI mount options
    nfs_opts    = "rw,{vers},rsize={size},wsize={size},timeo=600,retrans=2,hard,intr,noatime"
    nfs_opts_nc = "rw,{vers},rsize={size},wsize={size},timeo=600,retrans=2,hard,intr,noatime,nconnect={nc}"

    entries: list[MountEntry] = []

    for m in vendors:
        for ver_key, vers_str in [("v3", "vers=3"), ("v4", "vers=4.2")]:
            export = m["exports"][ver_key]
            tag    = "nfs3" if ver_key == "v3" else "nfs4"
            is_v4  = ver_key == "v4"

            if is_v4:
                for nc in nconnect_values:
                    for size in block_sizes:
                        size_kb    = size // 1024
                        mountpoint = f"{mount_point_base}/{m['prefix']}_{tag}_{size_kb:04d}K_nc{nc:02d}"
                        opts       = nfs_opts_nc.format(vers=vers_str, size=size, nc=nc)
                        entries.append(MountEntry(export, mountpoint, opts))
            else:
                for size in block_sizes:
                    size_kb    = size // 1024
                    mountpoint = f"{mount_point_base}/{m['prefix']}_{tag}_{size_kb:04d}K"
                    opts       = nfs_opts.format(vers=vers_str, size=size)
                    entries.append(MountEntry(export, mountpoint, opts))

    return entries


def mount_nfs_paths(dry_run: bool = True) -> list[MountEntry]:
    """
    Create mount directories and run NFS mount commands.

    Args:
        dry_run: If True, print commands without executing. Default True.

    Returns:
        List of MountEntry objects that were processed.
    """
    entries = build_mount_entries()

    if dry_run:
        print(f"[DRY RUN] {len(entries)} mounts — no changes made.\n")
        for e in entries:
            print(f"  mkdir -p {e.mountpoint}")
            print(f"  {e.mount_cmd_str}\n")
        return entries

    mount_point_base = f"/mnt/tmp/{hostname}"

    # Create mount point directories
    print("CREATING MOUNT POINT DIRECTORIES:")
    for e in entries:
        try:
            os.makedirs(e.mountpoint, exist_ok=True)
            print(f"  [OK]   {e.mountpoint}")
        except OSError as exc:
            print(f"  [FAIL] {e.mountpoint} — {exc}")

    # Set ownership and permissions
    print(f"\nSETTING PERMISSIONS ON {mount_point_base}:")
    for cmd in [
        ["chown", "-Rv", "spillman:spillman", mount_point_base],
        ["chmod", "-Rv", "775",               mount_point_base],
    ]:
        subprocess.run(cmd, check=False)

    # Execute mounts
    print("\nMOUNTING NFS PATHS:")
    for e in entries:
        result = subprocess.run(e.mount_cmd, capture_output=True, text=True)
        status = "OK  " if result.returncode == 0 else "FAIL"
        print(f"  [{status}] {e.mount_cmd_str}")
        if result.returncode != 0 and result.stderr:
            print(f"         {result.stderr.strip()}")

    return entries


def find_entry(prefix: str, tag: str, size_kb: int, nc: int | None = None) -> MountEntry | None:
    """
    Look up a single MountEntry by its naming parameters.

    Args:
        prefix:  Vendor prefix — "ontap" or "onefs"
        tag:     NFS version tag — "nfs3" or "nfs4"
        size_kb: Block size in KB — e.g. 4, 8, 16, 32, 64, 128, 256, 512, 1024
        nc:      nconnect value (NFS4 only) — 1, 4, 8, or 16. Omit for NFS3.

    Returns:
        Matching MountEntry, or None if not found.
    """
    entries = build_mount_entries()
    if nc is not None:
        target = f"{prefix}_{tag}_{size_kb:04d}K_nc{nc:02d}"
    else:
        target = f"{prefix}_{tag}_{size_kb:04d}K"
    return next((e for e in entries if e.mountpoint.endswith(target)), None)


def mount_one(prefix: str, tag: str, size_kb: int, nc: int | None = None, dry_run: bool = True) -> MountEntry | None:
    """
    Mount a single NFS path identified by its naming parameters.

    Use this to deliberately establish the nconnect transport for a server
    before mounting the remaining paths — the kernel binds nconnect on the
    first mount to a given server and reuses that pool for all subsequent mounts.

    Args:
        prefix:  Vendor prefix — "ontap" or "onefs"
        tag:     NFS version tag — "nfs3" or "nfs4"
        size_kb: Block size in KB — e.g. 4, 8, 16, 32, 64, 128, 256, 512, 1024
        nc:      nconnect value (NFS4 only) — 1, 4, 8, or 16. Omit for NFS3.
        dry_run: If True, print command without executing. Default True.

    Returns:
        The MountEntry that was (or would be) mounted, or None if not found.

    Example — establish nconnect=8 on the ONTAP server before bulk mounting:
        mount_one("ontap", "nfs4", 64, nc=8, dry_run=False)
        mount_nfs_paths(dry_run=False)
    """
    entry = find_entry(prefix, tag, size_kb, nc)

    if entry is None:
        print(f"[ERROR] No mount entry found for: prefix={prefix!r}, tag={tag!r}, size_kb={size_kb}, nc={nc}")
        return None

    if dry_run:
        print(f"[DRY RUN] Would run:")
        print(f"  mkdir -p {entry.mountpoint}")
        print(f"  {entry.mount_cmd_str}")
        return entry

    # Create directory
    try:
        os.makedirs(entry.mountpoint, exist_ok=True)
        print(f"[OK]   mkdir -p {entry.mountpoint}")
    except OSError as exc:
        print(f"[FAIL] mkdir -p {entry.mountpoint} — {exc}")
        return entry

    # Execute mount
    result = subprocess.run(entry.mount_cmd, capture_output=True, text=True)
    status = "OK  " if result.returncode == 0 else "FAIL"
    print(f"[{status}] {entry.mount_cmd_str}")
    if result.returncode != 0 and result.stderr:
        print(f"       {result.stderr.strip()}")

    return entry


if __name__ == "__main__":
    mount_nfs_paths(dry_run=True)
    