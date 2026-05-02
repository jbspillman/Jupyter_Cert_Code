# provision_onefs_api.py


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


def create_onefs_smb(log, dev):

    log.info("create_onefs_smb")
    # log.info(pj(dev))

    protocol = "smb" 
    share_key = {}
    vendor = dev["vendor"].upper()
    version = dev['version']
    vendor_suite = f"{dev['vendor']} {dev['version']}"
    
    vendor_software = dev["version"].split(' ')[0].upper()
    vendor_handle = f"{vendor}_{vendor_software}".upper()

    title_large(log, f"[CREATE_SMB] Environment for: {vendor_suite} STARTING")
    # log.blank()
    
    cluster_name = dev["cluster_name"]
    device = dev["device_management"]
    super_user = dev["username_super"]
    super_pass = dev["password_super"]
    dns_ext = device.split('-mgmt')[1].lstrip('.').rstrip(".")
    api_base = f'https://{device}:8080/platform'

    ad_users_groups_json = os.path.join('app_config', 'ad_users_groups.json')
    onefs_smb_shares_json = os.path.join('app_config', 'onefs_smb_shares.json')

    with open(ad_users_groups_json, 'r', encoding="utf-8") as file:
        ad_users_groups = json.load(file)
    # log.info(pj(ad_users_groups))

    ''' this is going to be way different than ONTAP. '''
    with open(onefs_smb_shares_json, 'r', encoding="utf-8") as file:
        onefs_smb_shares = json.load(file)

    # 

    ''' do stuff to cluster '''
    api = API_Connection_Manager(api_base, username=super_user, password=super_pass, verify_ssl=False)
    api.connect()

    zones_dict = get_zones_by_protocol(log, api, protocol)   
    zone_ad = zones_dict["zone01"]["zone_domain"]
    zone_name = zones_dict["zone01"]["zone_name"]
    zone_path = zones_dict["zone01"]["zone_path"]
    zone_settings = zones_dict["zone01"]["settings"]



    adug = ad_users_groups["smb_share_acl_list"]
    share_acls = []
    for acls in adug:
        acls_str = str(acls).replace('|ad_domain_name|', str(zone_ad).upper())
        acls = ast.literal_eval(acls_str)
        share_acls.append(acls)

    # log.info(share_acls)
    share_names = []
    share_smb_path_list = []
    index = 0
    for qitem in onefs_smb_shares:
        
        share_name = qitem["qtree"]
        share_comment = qitem["share_description"]
        share_properties = qitem["share_properties"]
        share_path = f'{zone_path}/{share_name}'
        share_smb_path = f"\\\\{zone_name}.{cluster_name}.{dns_ext}\\{share_name}"
        
        job_state = 0
        while job_state != 201:
            index += 1
            znum = str(index).zfill(3)
            job_state, job_message = create_shares(log, api, zone_name, share_name, share_path, share_comment, share_properties, share_acls, share_smb_path)
            if job_state == 201:
                share_names.append(share_name)
                share_smb_path_list.append(share_smb_path)

            else:
                share_name_next = f'{share_name}_{znum}'
                share_path_next = f'{zone_path}/{share_name_next}'
                share_smb_path_next = f"\\\\{zone_name}.{cluster_name}.{dns_ext}\\{share_name_next}"
                job_state, job_message = create_shares(log, api, zone_name, share_name_next, share_path_next, share_comment, share_properties, share_acls, share_smb_path_next)
                # log.info(f'{job_state} | {job_message} | {share_name}')
                time.sleep(3)

            if index >= 10:
                break


        # log.info(pj(item))

    api.disconnect()

    # log.blank()
    title_large(log, f"[CREATE_SMB] Environment for: {vendor_suite} FINISHED")
    # log.blank()
    return share_key


def destroy_onefs_smb(log, decomm_key):
    ditem = decomm_key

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
    # log.blank()

    
    ''' do stuff to cluster '''
    api = API_Connection_Manager(api_base, username=super_user, password=super_pass, verify_ssl=False)
    api.connect()

    for share_name in share_names:
        delete_shares(log, api, svm_uuid, share_name)

    delete_volume(log, api, svm_name, svm_uuid, volume_name)

    api.disconnect()
    # log.blank()
    title_large(log, f"[DESTROY_SMB] Environment for: {vendor_suite} FINISHED")
    # log.blank()


def create_onefs_nfs(log, dev):
    protocol = "nfs" 
    share_key = {}
    vendor = dev["vendor"].upper()
    version = dev['version']
    vendor_suite = f"{dev['vendor']} {dev['version']}"
    
    vendor_software = dev["version"].split(' ')[0].upper()
    vendor_handle = f"{vendor}_{vendor_software}".upper()

    title_large(log, f"[CREATE_{protocol.upper()}] Environment for: {vendor_suite} STARTING")
    # log.blank()


    # log.blank()
    title_large(log, f"[CREATE_{protocol.upper()}] Environment for: {vendor_suite} FINISHED")
    # log.blank()
    return share_key


def destroy_onefs_nfs(log, decomm_key):
    ditem = decomm_key
    vendor_suite = ditem["vendor_suite"]

    title_large(log, f"[DESTROY_NFS] Environment for: {vendor_suite} STARTING")
    # log.blank()

    # log.blank()
    title_large(log, f"[DESTROY_NFS] Environment for: {vendor_suite} FINISHED")
    # log.blank()


''' ####################################### '''
''' --------------------------------------- '''
''' CREATE|DESTROY SMB FUNCTIONS BELOW HERE '''
''' --------------------------------------- '''
''' ####################################### '''


def get_zones_by_protocol(log, api, protocol):

    # isi --debug smb settings global view
    # GET ['protocols', 'smb', 'settings', 'global']
    # settings

    smb_global_settings = {}
    smb_enabled = False
    ep = f'/protocols/smb/settings/global'
    data = api.get(ep)
    try:
        smb_global_settings = data["settings"]
        smb_enabled = data["settings"]["service"]
        
    except KeyError:
        log.error('✗ unable to get smb service status from cluster.')
        return None, None, None

    # isi --debug zone list  GET ['zones']
    ep = f'/zones'
    data = api.get(ep)
    zones_list = []
    try:
        records = data["zones"]
        for record in records:
            zone_id = record["id"]
            zone_name = record["name"]
            zone_path = record["path"]
            zone_auth_providers = record["auth_providers"]
            for zap in zone_auth_providers:
                if 'lsa-activedirectory-provider' in zap:
                    ad_domain_name = zap.split('lsa-activedirectory-provider:')[1].replace("'", "").replace('"', "")
                    k = {
                        "zone_id": zone_id,
                        "zone_name": zone_name,
                        "zone_path": zone_path,
                        "zone_domain": ad_domain_name
                    }
                    if k not in zones_list:
                        # log.info(f' >> found zone with AD: {k}')
                        zones_list.append(k)

        # return None, None, None
    except KeyError:
        log.error('✗ unable to get zones from cluster.')
        return None, None, None


    # isi --debug smb settings zone view --zone=zone01 
    # GET ['protocols', 'smb', 'settings', 'zone']
    # args={'scope': 'effective', 'zone': 'zone01'}
    # settings

    zones_smb_dict = {
        "global": smb_global_settings,
    }

    if len(zones_list) > 0:
        for z in zones_list:
            zone_id = z["zone_id"]
            zone_name = z["zone_name"]
            zone_path = z["zone_path"]
            zone_domain = z["zone_domain"]
            ep = f'/protocols/smb/settings/zone?zone={zone_id}'
            data = api.get(ep)
            try:
                zone_settings = data["settings"]
                zk = {
                    "zone_name": zone_name,
                    "zone_path": zone_path,
                    "zone_domain": zone_domain,
                    "settings": zone_settings
                }
                zones_smb_dict[zone_id] = zk
            except KeyError:
                log.error('✗ unable to get zone smb settings from cluster.')
                
    # log.info(pj(zones_smb_dict))
    return zones_smb_dict



def create_shares(log, api, zone_name, share_name, share_path, share_comment, share_properties, acls_list, share_smb_path):
    # log.info(f'create_shares for onefs entered... ')
    # log.info(f'zone_name:         {zone_name}')
    # log.info(f'share_name:        {share_name}')
    # log.info(f'share_path:        {share_path}')
    # log.info(f'share_comment:     {share_comment}')
    # log.info(f'share_properties:  {share_properties}')
    # log.info(f'acls_list:         {acls_list}')
    # log.info(f'share_smb_path:    {share_smb_path}')

    # isi --debug smb shares create --zone=zone01 --name=smbX_fake --path="/ifs/zone01/smbX_fake" --create-path --browsable=true --description="thisisdescript" --smb3-encryption-enabled=false --access-based-enumeration-root-only=true --access-based-enumeration=true --ntfs-acl-support=true
    # POST ['protocols', 'smb', 'shares']
    # args={'zone': 'zone01'}
    # body={'name': 'smbX_fake', 'path': '/ifs/zone01/smbX_fake', 'create_path': True, 'browsable': True, 'description': 'thisisdescript', 'smb3_encryption_enabled': False, 'access_based_enumeration_root_only': True, 'access_based_enumeration': True, 'ntfs_acl_support': True}
    # 2026-04-13 00:34:38,848 DEBUG rest.py:113: <<<(201, {'content-type': 'application/json', 'allow': 'GET, POST, DELETE, HEAD', 'location': '/protocols/smb/shares/smbX_fake', 'status': '201 Created'}, b'\n{\n"id" : "smbX_fake"\n}\n')

    ep = f'/protocols/smb/shares/?zone={zone_name}'
    shr_payload = {
        'name': f'{share_name}', 
        'path': f'{share_path}', 
        'create_path': True, 
        'browsable': True, 
        'description': f'{share_comment}', 
        'smb3_encryption_enabled': False, 
        'access_based_enumeration_root_only': True, 
        'access_based_enumeration': True, 
        'ntfs_acl_support': True
    }
    shr_rc, shr_msg = api.post(ep, payload=shr_payload)
    if shr_rc == 201:
        #log.success(f' ✓ Success - Share Created (201) for SMB Testing: {share_smb_path}')
        log.info(f' ✓ Success - Share Created (201) for SMB Testing: {share_smb_path}')
        job_state = "success"
        return shr_rc, job_state
       
    elif shr_rc == 409:
        #log.success(f' ✓ Success - Share Exists (409) for SMB Testing: {share_smb_path}')
        log.info(f' ✓ Success - Share Exists (409) for SMB Testing: {share_smb_path}')
        job_state = "exists"
        return shr_rc, job_state
    else:
        log.error(f' ✗ Failure - Share provisioning failed : {share_name} > {shr_rc} | {shr_msg}')
        return None, None





import logging
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
log = logging.getLogger(__name__)  

device_dict = {
    "vendor": "Dell",
    "version": "OneFS 9.10.0.0",
    "cluster_name": "onefs01",
    "device_management": "onefs01-mgmt.lab.home.net",
    "device_management_ip": "10.0.0.11",
    "notes": "simulator",
    "username_super": "root",
    "password_super": "usmcr1"
}

create_onefs_smb(log, device_dict)

exit(0)