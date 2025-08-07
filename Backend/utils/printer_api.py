import requests
from config.config import Config

def send_to_printer(stl_path):
    headers = {"X-Api-Key": Config.OCTOPRINT_KEY}
    files = {"file": open(stl_path, 'rb')}
    res = requests.post(Config.OCTOPRINT_API, files=files, headers=headers)
    return res.status_code == 201
