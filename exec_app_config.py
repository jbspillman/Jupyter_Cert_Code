# exec_app_config.py
import os
import json


def get_lab_config(log, id=None)-> dict:
    folder_name = os.path.dirname(os.path.abspath(__file__))
    lab_config_json = os.path.join(folder_name, 'app_config', 'lab_config.json')
    
    if not os.path.exists(lab_config_json):
        log.warning(f'There is no configuration stored for this application.')
        log.info(f'Please create: {lab_config_json}.')
        return None

    try:
        with open(lab_config_json, 'r', encoding="utf-8") as file:
            config_list = json.load(file)
    except FileNotFoundError:
        log.critical(f"Error: The file '{lab_config_json}' was not found.") # Handles a missing file
        return {}
    except json.JSONDecodeError:
        log.critical("Error: Failed to decode JSON from the file. Check for malformed JSON data.") # Handles invalid JSON syntax
        return {}        

    if id is None:
        log.warning(f'There was no "id" parameter passed to the function.')
        
        ids_only = []
        for item in config_list:
            id_key = item["id"]
            ids_only.append(id_key)
            print(id_key)

        log.info(f'Please send the "id" of the dictionary to return:')
        pretty_example = json.dumps(ids_only, indent=4)
        log.info(f"Example ID's:\n {pretty_example}")
        return None
        
    elif id == "all":
        return config_list

    else:
        for item in config_list:
            id_key = item["id"]
            if id_key == id:
                return item
    return None


def load_creds(log, target_id=None, target_name=None)-> str:
    
    if id is None:
        return None
    if target_name is None:
        return None

    folder_name = os.path.dirname(os.path.abspath(__file__))
    lab_ad_users_groups_json = os.path.join(folder_name, 'app_config', 'ad_users_groups.json')
    with open(lab_ad_users_groups_json, 'r', encoding="utf-8") as file:
        ad_config_list = json.load(file)

    users_in_target = ad_config_list[target_id]
    for usr in users_in_target:
        if usr["name"] == target_name:
            p = usr["password"]
            return p


    return None

