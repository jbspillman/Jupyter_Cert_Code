import os


provision_folder = os.path.join(os.path.dirname(__file__), "app_provision")
os.makedirs(provision_folder, exist_ok=True)

print('provision_folder:', provision_folder)


