import os
import shutil
import socket

hostname = socket.gethostname()


def mount_fstab_config(dry_run=True):
    # wsize, rsize mount options
    block_sizes = [4096, 8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576]
    # nconnect values applied only to NFS4 mounts
    nconnect_values = [1, 4, 8, 16]
    # vendor based mount structure
    mounts = [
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
        }
    ]
    nfs_opts     = "rw,{vers},rsize={size},wsize={size},timeo=600,retrans=2,hard,intr,noatime,_netdev"
    nfs_opts_nc  = "rw,{vers},rsize={size},wsize={size},timeo=600,retrans=2,hard,intr,noatime,_netdev,nconnect={nc}"

    # setup mount text for fstab
    mount_point_base = "/mnt/tmp"
    lines = []
    local_paths = []

    for m in mounts:
        lines.append(f"{'#' * 80}")
        lines.append(f"# {m['vendor']}")

        for ver_key, vers_str in [("v3", "vers=3"), ("v4", "vers=4.2")]:
            export = m["exports"][ver_key]
            tag = "nfs3" if ver_key == "v3" else "nfs4"
            is_v4 = ver_key == "v4"

            if is_v4:
                for nc in nconnect_values:
                    lines.append(f"# {vers_str} nconnect={nc}")
                    for size in block_sizes:
                        size_kb = size // 1024
                        mountpoint = f"{mount_point_base}/{hostname}/{m['prefix']}_{tag}_{size_kb:04d}K_nc{nc:02d}"
                        if mountpoint not in local_paths:
                            local_paths.append(mountpoint)
                        opts = nfs_opts_nc.format(vers=vers_str, size=size, nc=nc)
                        lines.append(f"{export:<60} {mountpoint:<55} nfs     {opts}   0 0")
                    lines.append("")
            else:
                lines.append(f"# {vers_str}")
                for size in block_sizes:
                    size_kb = size // 1024
                    mountpoint = f"{mount_point_base}/{hostname}/{m['prefix']}_{tag}_{size_kb:04d}K"
                    if mountpoint not in local_paths:
                        local_paths.append(mountpoint)
                    opts = nfs_opts.format(vers=vers_str, size=size)
                    lines.append(f"{export:<60} {mountpoint:<55} nfs     {opts}   0 0")
                lines.append("")
    
    # creating text for fstab
    output = "\n".join(lines)

    # send details to list.
    output_as_list = []
    for line in output.split('\n'):
        line = line.rstrip()
        if line.startswith('#'):
            continue
        if line:
            output_as_list.append(line)

    if dry_run:
        return mounts, output_as_list

    # wait for edit confirmation
    print('EDIT FSTAB TO INCLUDE THE FOLLOWING:')
    print(output)
    input("\nPress Enter to continue once edited (or Ctrl+C to exit)...")        

    # create local mount paths
    print("MOUNT POINTS TO CREATE:")
    for lp in local_paths:
        folder_state = "FAIL"
        if os.path.exists(lp):
            folder_state = "PASS"
        else:
            os.makedirs(lp, exist_ok=True)
            folder_state = "PASS"
        print(f'Creating Folder: {lp} - {folder_state}')

    # open security to my user
    print("SETTING SECURITY ON LOCAL PATHS:")
    print('mount_point_base:', mount_point_base)
    chown_cmd = f'chown -Rv spillman:spillman {mount_point_base}'
    chmod_cmd = f'chmod -Rv 775 {mount_point_base}'
    os.system(chown_cmd)
    os.system(chmod_cmd)

    # mount the paths
    # print("MOUNTING PATHS 1x1 (may need sudo):")
    # for lp in local_paths:
    #     mnt_cmd = f'sudo mount {lp}'
    #     os.system(mnt_cmd)

    # # reload system daemon
    # reld = f'sudo systemctl daemon-reload'
    # os.system(reld)

    # Write to file
    fstab_config = os.path.join("app_config", "fstab_generated.txt")
    with open(fstab_config, "w") as f:
        f.write(output)

    # print('VALIDATION PATHS ARE MOUNTED:')
    # total_paths = len(local_paths)
    # x = 0
    # for lp in local_paths:
    #     x += 1
    #     print('')
    #     print(f' > check for {lp}')
    #     check_mnt = f'mount | grep -i {lp} | grep -v ".snapshot"'
    #     os.system(check_mnt)
    #     print('')
    #     print('')
    
    return mounts, output_as_list
