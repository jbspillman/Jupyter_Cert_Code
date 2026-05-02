from exec_logger import title_large , title_small
from exec_api import API_Connection_Manager
from exec_ssh import SSHClient
import ast
import json
import time
import os

star1 = f'*'
star2 = f'**'


def pj(input_json):
    return json.dumps(input_json, indent=4)


def create_ontap_smb(log, dev):
    protocol = "smb" 
    share_key = {}
    vendor = dev["vendor"].upper()
    version = dev['version']
    vendor_suite = f"{dev['vendor']} {dev['version']}"
    
    vendor_software = dev["version"].split(' ')[0].upper()
    vendor_handle = f"{vendor}_{vendor_software}".upper()

    title_large(log, f"[CREATE_SMB] Environment for: {vendor_suite} STARTING")
    log.blank()
    
    cluster_name = dev["cluster_name"]
    device = dev["device_management"]
    super_user = dev["username_super"]
    super_pass = dev["password_super"]
    dns_ext = device.split('-mgmt')[1].lstrip('.').rstrip(".")
    api_base = f'https://{device}/api'

    ad_users_groups_json = os.path.join('app_config', 'ad_users_groups.json')
    ontap_smb_qtree_shares_json = os.path.join('app_config', 'ontap_smb_qtree_shares.json')

    with open(ad_users_groups_json, 'r', encoding="utf-8") as file:
        ad_users_groups = json.load(file)

    with open(ontap_smb_qtree_shares_json, 'r', encoding="utf-8") as file:
        ontap_smb_qtree_shares = json.load(file)


    ''' do stuff to cluster '''
    api = API_Connection_Manager(api_base, username=super_user, password=super_pass, verify_ssl=False)
    api.connect()

    ''' get svm and uuid of a svm with the protocol running '''
    svm_name, svm_uuid, svm_ad = get_svms_by_protocol(log, api, protocol)  
    #log.info(f'svm: {svm_name} {svm_uuid} {svm_ad}')
    vol_exists, volume_name = get_volumes(log, api, svm_name, svm_uuid)
    #log.info(f'vol: {vol_exists} {volume_name}')

    if not vol_exists:
        least_used_aggr = get_aggregate_capacity(log, api)
        aggregate_name = least_used_aggr["aggregate_name"]
        aggregate_uuid = least_used_aggr["aggregate_uuid"]
        # log.info(f'aggregate_name: {aggregate_name}')
        # log.info(f'aggregataggregate_uuide_name: {aggregate_uuid}')
        job_state, job_uuid = create_test_volume(log, api, svm_name, svm_uuid, volume_name, aggregate_name, aggregate_uuid)
        if job_state != "success":
            exit(911)

    qtree_paths = []
    for qitem in ontap_smb_qtree_shares:
        qtree_name = qitem["qtree"]
        job_state, job_uuid, qtree_path = create_qtree(log, api, svm_name, volume_name, qtree_name)
        #log.info(f'{job_state} | {job_uuid} | {qtree_path}')
        qtree_paths.append(qtree_path)

    adug = ad_users_groups["smb_share_acl_list"]
    share_acls = []
    for acls in adug:
        acls_str = str(acls).replace('|ad_domain_name|', str(svm_ad).upper())
        acls = ast.literal_eval(acls_str)
        share_acls.append(acls)
    share_names = []
    share_smb_path_list = []
    index = 0
    for qitem in ontap_smb_qtree_shares:
        qtree_name = qitem["qtree"]
        share_name = qtree_name
        share_comment = qitem["share_description"]
        share_properties = qitem["share_properties"]
        share_path = qtree_paths[index]
        share_names.append(share_name)
        share_smb_path = f"\\\\{svm_name}.{dns_ext}\\{share_name}"
        share_smb_path_list.append(share_smb_path)
        job_state, job_uuid = create_shares(log, api, svm_name, share_name, share_path, share_comment, share_properties, share_acls)
        #log.info(f'{job_state} | {job_uuid} | {share_name}')
        index += 1

    api.disconnect()

    share_key = {
        "vendor_suite": vendor_suite,
        "vendor": vendor,
        "version": version,
        "device": device,
        "cluster_name": cluster_name,
        "api_base": api_base,
        "super_user": super_user,
        "super_pass": super_pass,
        "svm_name": svm_name,
        "svm_uuid": svm_uuid,
        "volume_name": volume_name,
        "qtree_paths": qtree_paths,
        "share_names": share_names,
        "share_smb_paths": share_smb_path_list
    }

    provision_folder = os.path.join(os.path.dirname(__file__), "app_provision")
    os.makedirs(provision_folder, exist_ok=True)
    ontap_provision_json = os.path.join(provision_folder, 'ontap_smb_provision.json')
    with open(ontap_provision_json, "w", encoding="utf-8") as file_out:
        json.dump(share_key, file_out, indent=4)
    log.info(f'ontap_provision_json: {ontap_provision_json}')

    log.blank()
    title_large(log, f"[CREATE_SMB] Environment for: {vendor_suite} FINISHED")
    log.blank()


def destroy_ontap_smb(log):
    
    provision_folder = os.path.join(os.path.dirname(__file__), "app_provision")
    ontap_provision_json = os.path.join(provision_folder, 'ontap_smb_provision.json')
    if not os.path.exists(ontap_provision_json):
        log.error(f' ✗ Failure - Missing provisioning JSON File : {ontap_provision_json}')
        return False

    with open(ontap_provision_json, "r", encoding="utf-8") as file_in:
        ditem = json.load(file_in)
    
    vendor_suite = ditem["vendor_suite"]
    device = ditem["device"]
    cluster_name = ditem["cluster_name"]
    api_base = ditem["api_base"]
    super_user = ditem["super_user"]
    super_pass = ditem["super_pass"]
    svm_name = ditem["svm_name"]
    svm_uuid = ditem["svm_uuid"]
    volume_name = ditem["volume_name"]
    qtree_paths = ditem["qtree_paths"]
    share_names = ditem["share_names"]


    title_large(log, f"[DESTROY_SMB] Environment for: {vendor_suite} STARTING")
    log.blank()

    
    ''' do stuff to cluster '''
    api = API_Connection_Manager(api_base, username=super_user, password=super_pass, verify_ssl=False)
    api.connect()

    for share_name in share_names:
        delete_shares(log, api, svm_uuid, share_name)

    delete_volume(log, api, svm_name, svm_uuid, volume_name)

    api.disconnect()

    if os.path.exists(ontap_provision_json):
        os.remove(ontap_provision_json)

    log.blank()
    title_large(log, f"[DESTROY_SMB] Environment for: {vendor_suite} FINISHED")
    log.blank()


def create_ontap_nfs(log, dev):
    protocol = "nfs" 
    share_key = {}
    vendor = dev["vendor"].upper()
    version = dev['version']
    vendor_suite = f"{dev['vendor']} {dev['version']}"
    
    vendor_software = dev["version"].split(' ')[0].upper()
    vendor_handle = f"{vendor}_{vendor_software}".upper()

    title_large(log, f"[CREATE_{protocol.upper()}] Environment for: {vendor_suite} STARTING")
    log.blank()


    log.blank()
    title_large(log, f"[CREATE_{protocol.upper()}] Environment for: {vendor_suite} FINISHED")
    log.blank()
    return share_key


def destroy_ontap_nfs(log, decomm_key):
    ditem = decomm_key
    vendor_suite = ditem["vendor_suite"]

    title_large(log, f"[DESTROY_NFS] Environment for: {vendor_suite} STARTING")
    log.blank()

    log.blank()
    title_large(log, f"[DESTROY_NFS] Environment for: {vendor_suite} FINISHED")
    log.blank()


''' ####################################### '''
''' --------------------------------------- '''
''' CREATE|DESTROY SMB FUNCTIONS BELOW HERE '''
''' --------------------------------------- '''
''' ####################################### '''


def get_svms_by_protocol(log, api, protocol):
    ep = f'/svm/svms?fields=*'
    data = api.get(ep)

    svm_name = None
    svm_uuid = None
    svm_ad = None
    try:
        records = data["records"]
        for record in records:           
            svm_name = record["name"]
            svm_uuid = record["uuid"]
            svm_cifs_enabled = record["cifs"]["enabled"]
            try:
                svm_ad = record["cifs"]["ad_domain"]["fqdn"]
            except KeyError:
                svm_ad = None
            if svm_cifs_enabled and svm_ad is not None:
                return svm_name, svm_uuid, svm_ad
        return None, None, None
    except KeyError:
        log.error('✗ unable to get svms from cluster.')
        return None, None, None

def get_volumes(log, api, svm_name, svm_uuid):
    vol_increment = False
    volume_name_for_testing = f'certify_smb_access'
    
    volume_number = 1
    ep = f'/storage/volumes?is_constituent=false&svm.name={svm_name}&svm.uuid={svm_uuid}&fields={star1}&return_records=true&return_timeout=120'
    data = api.get(ep)
    try:
        records = data["records"]
        vol_found = False
        for record in records:
            volume_name = record["name"]
            
            if volume_name_for_testing.lower() in str(volume_name).lower():
                vol_found = True
                if vol_increment:
                    volume_number += 1
                    log.step(f'Increment volume: {volume_name}')
                else:
                    log.step(f'Skipping volume: {volume_name}')
        
        zvol_num = str(volume_number).zfill(3)
        test_volume_name = f"{volume_name_for_testing}_{zvol_num}"
        return vol_found, test_volume_name
    except KeyError:
        log.error('✗ Unable to get volumes from cluster.')
        return None

def get_aggregate_capacity(log, api):
    ep = f'/storage/aggregates?state=online&fields={star1}&return_records=true&return_timeout=120'
    data = api.get(ep)
    pct_used = 1000
    aggr_least_used = {}
    try:
        records = data["records"]
        for item in records:
            aggregate_uuid = item['uuid']
            aggregate_name = item['name']
            aggregate_total_gib = item['space']['block_storage']['size'] / (1024 ** 3)
            aggregate_used_gib = item['space']['block_storage']['used'] / (1024 ** 3)
            aggregate_avail_gib = item['space']['block_storage']['available'] / (1024 ** 3)
            aggregate_used_p = item['space']['block_storage']['used_percent']
            
            if aggregate_avail_gib > 9 and aggregate_used_p < pct_used:
                log.step(f'utilization lowest: aggregate_name: {aggregate_name} | aggregate_total_gib: {aggregate_total_gib} | aggregate_used_p: {aggregate_used_p}')
                pct_used = aggregate_used_p
                aggr_least_used = {
                    "aggregate_name": aggregate_name,
                    "aggregate_uuid": aggregate_uuid,
                    "aggregate_uuid": aggregate_uuid,
                    "aggregate_total_gib": aggregate_total_gib,
                    "aggregate_avail_gib": aggregate_avail_gib,
                    "aggregate_used_gib": aggregate_used_gib,
                    "aggregate_used_p": aggregate_used_p
                }
        return aggr_least_used
    except KeyError:
        log.error('✗ Unable to get aggregates from cluster.')
        return aggr_least_used

def create_test_volume(log, api, svm_name, svm_uuid, volume_name, aggregate_name, aggregate_uuid, size_str="10G", sec_style="ntfs", export_policy_name="default"):
    ''' POST to /storage/volumes '''


    volume_payload = {
        "_tags": [
            "team:storage_engineering",
            "environment:certification"
        ],
        "svm": {
            "name": f"{svm_name}",
            "uuid": f"{svm_uuid}"
        },
        "aggregates": [
            {
                "name": f"{aggregate_name}",
                "uuid": f"{aggregate_uuid}"
            }
        ],
        "name": f"{volume_name}",
        "size": f"{size_str}",
        "state": "online",
        "style": "flexvol",
        "type": "rw",
        "nas": {
            "export_policy": {
                "name": f"{export_policy_name}"
            },
            "security_style": f"{sec_style}",
            "path": f"/{volume_name}",
        },
        "qos": {
            "policy": {
                "name": "performance",
            }
        },
        "snapshot_policy": {
            "name": "none"
        },
        "space": {
            "snapshot": {
                "reserve_percent": 0
            }
        },
        "qos": {
            "policy": {
                "name": "performance"
            }
        }     
    }

    vol_rc, vol_msg = api.post(f'/storage/volumes?return_timeout=120&return_records=false', payload=volume_payload)
    if vol_rc == 201:
        log.success(f' ✓ Success - Volume Created (201) for SMB Testing: {svm_name}:{volume_name}')
        job_state = "success"
        job_uuid = vol_msg["job"]["uuid"]
        return job_state, job_uuid
    elif vol_rc == 409:
        log.success(f' ✓ Success - Volume Exists (409) for SMB Testing: {svm_name}:{volume_name}')
        job_state = "success"
        job_uuid = None
        return job_state, job_uuid
    else:
        log.error(f' ✗ Failure - Volume provisioning failed : {vol_rc} | {vol_msg}')
        return vol_rc, vol_msg

def create_qtree(log, api, svm_name, volume_name, qtree_name, sec_style="ntfs", export_policy_name="default"):
    ''' POST to /storage/qtrees '''
    qtree_payload = {
        "svm": {
            "name": f"{svm_name}"
        },
        "volume": {
            "name": f"{volume_name}",
        },
        "name": f"{qtree_name}",
        "security_style": f"{sec_style}",
    }
 
    # "export_policy": {
    #     "name": f"{export_policy_name}"
    # }

    qt_rc, qt_msg = api.post(f'/storage/qtrees?return_timeout=120&return_records=false', payload=qtree_payload)
    if qt_rc == 201:
        log.success(f' ✓ Success - Qtree Created (201) for SMB Testing: {svm_name}:/{volume_name}/{qtree_name}')
        job_state = "success"
        job_uuid = qt_msg["job"]["uuid"]
        return job_state, job_uuid, f'/{volume_name}/{qtree_name}'
    elif qt_rc == 400:
        log.success(f' ✓ Success - Qtree Exists (400) for SMB Testing: {svm_name}:/{volume_name}/{qtree_name}')
        job_state = "success"
        job_uuid = None
        return job_state, job_uuid, f'/{volume_name}/{qtree_name}'
    else:
        log.error(f' ✗ Failure - Qtree provisioning failed : {qtree_name} > {qt_rc} | {qt_msg}')
        return None, None, None

def create_shares(log, api, svm_name, share_name, share_path, share_comment, share_properties, acls_list):
    ''' POST to /protocols/cifs/shares '''
    
    share_payload = {
        "svm": {
            "name": f"{svm_name}"
        },
        "name": f"{share_name}",
        "path": f"{share_path}",
        "comment": f"{share_comment}",
        "acls": acls_list
    }
    merge_payload = share_payload | share_properties
    
    shr_rc, shr_msg = api.post(f'/protocols/cifs/shares?return_timeout=120&return_records=false', payload=merge_payload)
    if shr_rc == 201:
        log.success(f' ✓ Success - Share Created (201) for SMB Testing: \\\\{svm_name}\\{share_name}')
        job_state = "success"
        try:
            job_uuid = shr_msg["job"]["uuid"]
        except KeyError:
            job_uuid = None
        return job_state, job_uuid
    elif shr_rc == 409:
        log.success(f' ✓ Success - Share Exists (409) for SMB Testing: \\\\{svm_name}\\{share_name}')
        job_state = "success"
        return job_state, None
    else:
        log.error(f' ✗ Failure - Share provisioning failed : {share_name} > {shr_rc} | {shr_msg}')
        return None, None

def delete_shares(log, api, svm_uuid, share_name):
    ''' DELETE to /protocols/cifs/shares '''
    
    shr_rc = api.delete(f'/protocols/cifs/shares/{svm_uuid}/{share_name}')
    if shr_rc:
        log.success(f' ✓ Success - Share Delete PASS : {share_name}')
        return shr_rc
   
    else:
        log.error(f' ✗ Failure - Share Delete FAIL : {share_name}')
        return shr_rc

def delete_volume(log, api, svm_name, svm_uuid, volume_name):
    ''' deletes the volumes, which contains the qtrees '''

    volume_uuid = None
    ep1 = f'/storage/volumes?is_constituent=false&svm.name={svm_name}&svm.uuid={svm_uuid}&name={volume_name}&fields={star1}&return_records=true&return_timeout=120'
    data = api.get(ep1)
    records = data["records"]
    for record in records:
        volume_uuid = record["uuid"]
    
    if volume_uuid is not None:
        ''' DELETE to /storage/volumes/ '''
        del_ep = f'/storage/volumes/{volume_uuid}?force=true&return_timeout=120'
        vol_rc = api.delete(del_ep)
        if vol_rc:
            log.success(f' ✓ Success - Volume Delete PASS : {volume_name}')
            return vol_rc
    
        else:
            log.error(f' ✗ Failure - Volume Delete FAIL : {volume_name}')
            return vol_rc
    return False

def check_job_status(log, api, job_uuid):
        max_loops = 9
        loop_int = 1
        job_rc_loop = True

        while job_rc_loop:               
            jobs_ep = f'/cluster/jobs/{job_uuid}?fields=*'
            data = api.get(jobs_ep)
            try:
                job_state = data["state"]
            except TypeError:
                job_state = "NONE"

            try:
                job_message = data["message"]
            except TypeError:
                job_message = "NONE"

            try:
                job_code = data["code"]
                print(job_code)
            except TypeError:
                job_code = "NONE"

            if job_state == 'success':
                log.success(f' ✓ Job Completed. Loop: {loop_int} Code: {job_code} Message: {job_message}')
                time.sleep(.2)
                return "success"
            else:
                log.step(f' ⌛ Waiting on Job Completion status. Loop: {loop_int} Code: {job_code} Message: {job_message}')
                time.sleep(1)
                loop_int += 1
            if loop_int > max_loops:
                log.error(f' ✗ Unable to determine job status:  {data}')
                time.sleep(1)
                return False
