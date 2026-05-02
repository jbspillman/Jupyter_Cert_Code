# exec_storage_setup.py
from exec_logger import title_large, title_small
from exec_vendor_select import SELECTED_DEVICES
from provision_ontap_api import create_ontap_smb, destroy_ontap_smb, create_ontap_nfs, destroy_ontap_nfs
from provision_onefs_api import create_onefs_smb, destroy_onefs_smb, create_onefs_nfs, destroy_onefs_nfs
import time
import json



"""
+------------------------------+--------+---------------+--------------------------------------------------+
| Volume Name                  | Size   | Export Type   | Purpose                                          |
+------------------------------+--------+---------------+--------------------------------------------------+
| nfs_certify_rw               | 5  GB  | RW, NFS3+NFS4 | General + NFS3 + NFS4 behavioral tests           |
| nfs_certify_ro               | 5  GB  | RO, NFS3+NFS4 | Readonly enforcement and read-operation tests    |
| nfs_certify_large_io         | 5  GB  | RW, NFS3+NFS4 | Large sequential I/O and parallel I/O perf       |
| nfs_certify_nfs4_acl         | 5  GB  | RW, NFS4 only | NFSv4 ACL tests (ACL mode may need explicit set) |
| nfs_certify_nfs4_delegation  | 5  GB  | RW, NFS4 only | Delegation tests (delegation enabled on export)  |
+------------------------------+--------+---------------+--------------------------------------------------+


+--------------------+-------------+----------------+------------------------+-----------------------------------------------+
| Share Name         | Volume Size | Auth Type      | Special Config         | Purpose                                       |
+--------------------+-------------+----------------+------------------------+-----------------------------------------------+
| CERTIFY_ANON       | 5 GB        | Anonymous      | Guest access enabled   | Anonymous enumeration + access-blocked tests  |
| CERTIFY_GENERAL    | 5 GB        | Domain + Local | Standard RW            | File ops, locking, concurrent I/O,            |
|                    |             |                |                        | dialect/signing/encryption                    |
| CERTIFY_LARGE_IO   | 5 GB        | Domain         | Standard RW            | Large file write + checksum, many small files |
| CERTIFY_ACL_ALLOW  | 5 GB        | Domain         | Explicit allow ACE     | ACL allow, inherit tests                      |
| CERTIFY_ACL_DENY   | 5 GB        | Domain         | Explicit deny ACE      | ACL deny tests                                |
| CERTIFY_AUDIT      | 5 GB        | Domain         | SACL auditing enabled  | Audit event tests (create, delete, deny)      |
+--------------------+-------------+----------------+------------------------+-----------------------------------------------+

"""

def setup_storage_environment(log, setup_action: str) -> None:

    log.info(f"Called [setup_storage_environment] with [{setup_action}]")

    for alias, dev in SELECTED_DEVICES.items():
        asset_list = None
        vendor = dev["vendor"].upper()
        vendor_suite = f"{dev['vendor']} {dev['version']} {dev['cluster_name']}"

        vendor_software = dev["version"].split(' ')[0].upper()
        vendor_handle = f"{vendor}_{vendor_software}".upper()

        title_large(log, f"{setup_action.upper()} Environment for: {vendor_suite} STARTING")
        time.sleep(3)

        if "create" in setup_action:
            action = "create"
        elif "destroy" in setup_action:
            action = "destroy"
        else:
            action = None

        if "smb" in setup_action:
            protocol = "smb"
        elif "nfs" in setup_action:
            protocol = "nfs"
        else:
            protocol = None

        if action is None or protocol is None:
            log.warning(f'no action or protocol found to perform: {setup_action}')
            title_large(log, f"{setup_action.upper()} Environment for: {vendor_suite} FINISHED")
            return []

        if vendor_handle == "NETAPP_ONTAP":
            
            if action == "create":
                if protocol == "smb":
                    create_ontap_smb(log, dev)
                if protocol == "nfs":
                    create_ontap_nfs(log, dev)

            if action == "destroy":
                if protocol == "smb":
                    destroy_ontap_smb(log)
                if protocol == "nfs":
                    destroy_ontap_nfs(log)


        elif vendor_handle == "DELL_ONEFS":
            
            if action == "create":
                if protocol == "smb":
                    create_onefs_smb(log, dev)
                if protocol == "nfs":
                    create_onefs_nfs(log, dev)

            if action == "destroy":
                if protocol == "smb":
                    destroy_onefs_smb(log)
                if protocol == "nfs":
                    destroy_onefs_nfs(log)

            
        else:
            asset_list = None
            vendor_handle = None

        title_large(log, f"{setup_action.upper()} Environment for: {vendor_suite} FINISHED")
        return asset_list


