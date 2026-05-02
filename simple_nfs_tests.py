from exec_logger import get_logger
from mount_paths_v3 import mount_nfs_paths, mount_one
from datetime import datetime
import subprocess
import socket
import shutil
import json
import time
import os


hostname = socket.gethostname()
# Format: YYYY-MM-DD_HH-MM-SS (e.g., 2023-10-27_15-30-45)

log_dir = f"/mnt/tmp/{hostname}/logs"
os.makedirs(log_dir, exist_ok=True)
log = get_logger("simple-nfs-test", log_dir=log_dir, datetime_fmt="%Y-%m-%d %H:%M:%S")

# Solid lines
lines_80 = '-' * 80   # ---------------
dashd_80 = '─' * 80   # ───────────────
equal_80 = '=' * 80   # ===============
stars_80 = '*' * 80   # ***************
stars_25 = '*' * 25   # ***************
equal_25 = '=' * 25   # ===============

# Dividers
thick  = '▓' * 80     # ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
medium = '▒' * 80     # ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
light  = '░' * 80     # ░░░░░░░░░░░░░░░░░░░░



def check_mounted_path(path_to_check=None):
    if path_to_check is None:
        return False

    result = subprocess.run(
        ["findmnt", "-t", "nfs,nfs4", "--output", "TARGET,SOURCE,FSTYPE,OPTIONS", "--json"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"findmnt failed: {result.stderr}")
        return []
    data = json.loads(result.stdout)
    data_list = data["filesystems"]
    for d in data_list:
        if path_to_check in d['target']:
            return True
    return False


def mount_the_path(path_to_mount=None):
    if path_to_mount is None:
        return False

    os.makedirs(path_to_mount, exist_ok=True)
    result = subprocess.run(
        ["mount", "-v", f"{path_to_mount}"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"mount failed: {result.stderr}")
        return False
    else:
        result_text = result.stdout.strip().splitlines()
        log.info(f'MOUNT:  {result_text}')
        return True


def unmount_nfs_mount(path_to_mount=None):
    if path_to_mount is None:
        return False
    
    result = subprocess.run(
        ["umount", "-fv", f"{path_to_mount}"],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(f"mount failed: {result.stderr}")
        return False
    else:
        result_text = result.stdout.strip().splitlines()
        log.info(f'UNMOUNT:  {result_text}')
        return True        


def large_file_test(dts, folder, size_in_mb, info_ooo, info_one, info_two):
    test_name = 'large_sequential_io'
    test_description = f"Verify that {size_in_mb}MB file can be written and read sequentially."
    log.info(f'{equal_80}')
    log.info(f"TEST: NFS Large File Sequential read/write with {size_in_mb}MB file")
    log.info(f"DESCRIPTION: {test_description}")
    log.info(f"INFO:  > {info_ooo} ")
    log.info(f"INFO:  > {info_one} ")
    log.info(f"INFO:  > {info_two} ")
    log.info(f'{equal_80}')
    
    folder = os.path.join(folder, hostname)
    os.makedirs(folder, exist_ok=True)

    filename_large = f"{dts}.bin"
    test_file = os.path.join(folder, filename_large)

    write_mbps = 0
    read_mbps = 0

    chunk_size = 1024 * 1024
    log.info(f"✓ Large file I/O test started")

    log.step(f"> Phase 1: Sequential WRITE ({size_in_mb}MB)")
    start = time.time()
    try:
        with open(test_file, 'wb') as f:
            for i in range(size_in_mb):
                f.write(os.urandom(chunk_size))
                if (i + 1) % 100 == 0:
                    elapsed = time.time() - start
                    rate = (i + 1) / elapsed
                    log.info(f"  Progress: {i+1}/{size_in_mb}MB ({rate:.1f} MB/s)")
        write_time = time.time() - start
        write_mbps = size_in_mb / write_time
        log.step(f"✓ Phase 1: Write completed: {size_in_mb}MB in {write_time:.2f}s ({write_mbps:.2f} MB/s)")
    except OSError as error:
        log.error(f"✓ Phase 1: Write failed:  {error})")

    log.step(f"> Phase 2: Sequential READ ({size_in_mb}MB)")
    start = time.time()
    try:
        bytes_read = 0
        with open(test_file, 'rb') as f:
            while True:
                chunk = f.read(chunk_size)
                if not chunk:
                    break
                bytes_read += len(chunk)
                
        read_time = time.time() - start
        read_mbps = size_in_mb / read_time
        log.step(f"✓ Phase 2: Read completed: {size_in_mb}MB in {read_time:.2f}s ({read_mbps:.2f} MB/s)")
    except OSError as error:
        log.error(f"✓ Phase 2: Read failed:  {error})")

    log.info(f'{test_name}, {test_description} {size_in_mb}MB - Write: {write_mbps:.2f} MB/s, Read: {read_mbps:.2f} MB/s" ')
    log.info(f"✓ Large file I/O test completed")    


def small_file_test(dts, folder, number_of_files, info_ooo, info_one, info_two):
    test_name = 'small_file_performance'
    test_description = f"Measure performance of creating, reading, and deleting {number_of_files} small files."
    log.info(f'{equal_80}')
    log.info("TEST: NFS Small File Performance")
    log.info(f"DESCRIPTION: {test_description}")
    log.info(f"INFO:  > {info_ooo} ")
    log.info(f"INFO:  > {info_one} ")
    log.info(f"INFO:  > {info_two} ")    
    log.info(f'{equal_80}')

    folder = os.path.join(folder, hostname)
    os.makedirs(folder, exist_ok=True)

    test_subdir = os.path.join(folder)
    os.makedirs(test_subdir, exist_ok=True)

    log.step(f"Phase 1: Creating {number_of_files} small files")
    start = time.time()
    for i in range(number_of_files):
        filepath = os.path.join(test_subdir, f'small_{i:04d}.bin')
        with open(filepath, 'w') as f:
            f.write(f"{i}")
        if (i + 1) % 1000 == 0:
            elapsed = time.time() - start
            rate = (i + 1) / elapsed
            log.info(f"  Progress: {i+1}/{number_of_files} ({rate:.0f} files/s)")
    create_time = time.time() - start
    create_rate = number_of_files / create_time
    log.step(f"✓ Created {number_of_files} files in {create_time:.2f}s ({create_rate:.0f} ops/s)")

    log.step(f"Phase 2: Reading {number_of_files} files")
    start = time.time()
    for i in range(number_of_files):
        filepath = os.path.join(test_subdir, f'small_{i:04d}.bin')
        with open(filepath, 'r') as f:
            _ = f.read()

        if (i + 1) % 1000 == 0:
            elapsed = time.time() - start
            rate = (i + 1) / elapsed
            log.info(f"  Progress: {i+1}/{number_of_files} ({rate:.0f} files/s)")

    read_time = time.time() - start
    read_rate = number_of_files / read_time
    log.step(f"✓ Read {number_of_files} files in {read_time:.2f}s ({read_rate:.0f} ops/s)")

    log.step(f"Phase 3: Deleting {number_of_files} files")
    start = time.time()
    for i in range(number_of_files):
        filepath = os.path.join(test_subdir, f'small_{i:04d}.bin')
        os.remove(filepath)

        if (i + 1) % 1000 == 0:
            elapsed = time.time() - start
            rate = (i + 1) / elapsed
            log.info(f"  Progress: {i+1}/{number_of_files} ({rate:.0f} files/s)")

    delete_time = time.time() - start
    delete_rate = number_of_files / delete_time
    log.step(f"✓ Deleted {number_of_files} files in {delete_time:.2f}s ({delete_rate:.0f} ops/s)")

    log.info(f"✓ Small file performance test completed")
    log.info(f'{test_name}, {test_description} {number_of_files} files - Create: {create_rate:.0f} ops/s, Read: {read_rate:.0f} ops/s, Delete: {delete_rate:.0f} ops/s')


def create_tests():

    # Config
    num_files_list = [1000, 500, 100]
    file_sizes_list = [32, 64, 128]
    zip_list = list(zip(num_files_list, file_sizes_list))
    
    all_tests = []
    local_paths = []
    vendor_mounts = []

    for v in mount_info_list:
        print()
        print()
        print()
        print(f'{thick}')
        vendor = v["vendor"]
        prefix = v["prefix"]
        for line in mount_list:
            line = line.strip()
            if prefix in line:

                fields = line.strip().split()
                remote_path = fields[0] 
                local_path = fields[1]
                mount_options = fields[3]
                block_size = mount_options.split(',rsize=')[1].split(',')[0]
                protocol_version = mount_options.split(',vers=')[1].split(',')[0]
                if '3' in protocol_version:
                    tag = "nfs3"
                else:
                    tag = "nfs4"

                nconnect = 1
                if 'nconnect' in mount_options:
                    nconnect = mount_options.split(',nconnect=')[1].strip()
                nconnect = str(nconnect).zfill(2)

                for num_files, size_mb in zip_list:
                    print(f'{stars_25}')
                    print('vendor:'.ljust(30), vendor)
                    print('local_path:'.ljust(30), local_path)
                    print('remote_path:'.ljust(30), remote_path)
                    print('block_size:'.ljust(30), block_size)
                    print('protocol_version'.ljust(30), protocol_version)
                    print('nconnect'.ljust(30), nconnect)
                    print('size_mb'.ljust(30), size_mb)
                    print('num_files'.ljust(30), num_files)
                    print(f'{stars_25}')
                    print('')
                    test_case = {
                        "vendor": vendor,
                        "export": remote_path,
                        "mount": local_path,
                        "nfs_version": protocol_version,
                        "nconnect": nconnect,
                        "wsize": block_size,
                        "rsize": block_size,
                        "file_size": size_mb,
                        "file_count": num_files,
                        "security": "sys",
                    }
                    if test_case not in all_tests:
                        all_tests.append(test_case)
                    if local_path not in local_paths:
                        local_paths.append(local_path)
    
    return all_tests                         


def execute_tests(list_of_tests):
    for nfs_dict in list_of_tests:
        nfs_server = nfs_dict["vendor"]
        nfs_mount = nfs_dict["mount"]
        nfs_export = nfs_dict["export"]
        nfs_version = nfs_dict["nfs_version"]
        nfs_nconnect = nfs_dict["nconnect"]
        nfs_wsize = nfs_dict["wsize"]
        nfs_rsize = nfs_dict["rsize"]
        nfs_security = nfs_dict["security"]
        size_mb = nfs_dict["file_size"]
        num_files = nfs_dict["file_count"]

        jp = json.dumps(nfs_dict, indent=4)
        log.step(jp)
        log.info(f'check_for: {nfs_mount}')
        is_mounted = check_mounted_path(nfs_mount)
        log.info(f'is_mounted:  {is_mounted}')
        if not is_mounted:
            mount_result = mount_the_path(nfs_mount)
            log.info(f"mount_result: {mount_result}")
            is_mounted = check_mounted_path(nfs_mount)
            log.info(f'is_mounted:  {is_mounted}')

        if is_mounted:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            test_folder_large = os.path.join(nfs_mount, 'nfs_test', f'{timestamp}', "large_files")
            test_folder_small = os.path.join(nfs_mount, 'nfs_test', f'{timestamp}', "small_files")
            info_ooo = f"{nfs_server} {nfs_version} @ {nfs_mount}"
            info_one = f'Nconnect: [{nfs_nconnect}] | Security: [{nfs_security}] | Wsize: [{nfs_wsize}] | Rsize: [{nfs_rsize}]'
            info_two = f'FileSize: {size_mb}MB - FileCount: {num_files}'
    
            large_file_test(timestamp, test_folder_large, size_mb, info_ooo, info_one, info_two)
            small_file_test(timestamp, test_folder_small, num_files, info_ooo, info_one, info_two)

        is_mounted = check_mounted_path(nfs_mount)
        log.info(f'is_mounted:  {is_mounted}')
        if is_mounted:
            if os.path.exists(test_folder_large):
                if os.path.isdir(test_folder_large):
                    shutil.rmtree(test_folder_large)

            if os.path.exists(test_folder_small):
                if os.path.isdir(test_folder_small):
                    shutil.rmtree(test_folder_small)
            
            unmount_nfs_mount(nfs_mount)
        log.blank()
       

while True:
    testing_list = create_tests()
    execute_tests(testing_list)
    log.warning('iteration done, sleep for 60, (or Ctrl+C to exit)')
    time.sleep(60)


exit(0)
