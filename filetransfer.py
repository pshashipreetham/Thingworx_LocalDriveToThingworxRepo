import os
import base64
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
 
THINGWORX_URL = "http://20.193.158.125:8080/Thingworx"
#"https://iotdev.suprajit.com/Thingworx"
APP_KEY = "c0f1c7e2-f431-409e-a118-9fe1ce9ade81"
#"250d15ac-5c03-4a49-b4e0-46124def52b0"
 
REPOSITORY_NAME ="FileRepo"
#"LocalFileFetchTrial.T"
REPO_FOLDER = "Reports"
#"MachineReports"
LOCAL_FOLDER = r"C:\Users\ALIEN\Desktop\IMAGE"
#"D:\Inspection Reports"
 
MAX_FILE_SIZE_MB = 10
REQUEST_TIMEOUT_SECONDS = 120
 
headers = {
    "appKey": APP_KEY,
    "Content-Type": "application/json",
    "Accept": "application/json"
}
 
url = f"{THINGWORX_URL}/Things/{REPOSITORY_NAME}/Services/SaveBinary"
 
session = requests.Session()
 
retry_strategy = Retry(
    total=3,
    connect=3,
    read=3,
    status=3,
    backoff_factor=2,
    status_forcelist=[408, 429, 500, 502, 503, 504],
    allowed_methods=["POST"]
)
 
adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("https://", adapter)
session.mount("http://", adapter)
 
uploaded_files = []
failed_files = []
 
if not os.path.exists(LOCAL_FOLDER):
    print(f"Local folder not found: {LOCAL_FOLDER}")
else:
    for filename in os.listdir(LOCAL_FOLDER):
        file_path = os.path.join(LOCAL_FOLDER, filename)
 
        if not os.path.isfile(file_path):
            continue
 
        file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
 
        if file_size_mb > MAX_FILE_SIZE_MB:
            print(f"Skipped large file: {filename} | Size: {file_size_mb:.2f} MB")
            failed_files.append(filename)
            continue
 
        try:
            print(f"Uploading: {filename} | Size: {file_size_mb:.2f} MB")
 
            with open(file_path, "rb") as file_obj:
                encoded_content = base64.b64encode(file_obj.read()).decode("utf-8")
 
            payload = {
                "path": f"{REPO_FOLDER}/{filename}",
                "content": encoded_content
            }
 
            response = session.post(
                url,
                headers=headers,
                json=payload,
                timeout=REQUEST_TIMEOUT_SECONDS
            )
 
            if response.status_code in [200, 201]:
                uploaded_files.append(filename)
                print(f"Uploaded: {filename}")
            else:
                failed_files.append(filename)
                print(f"Failed: {filename}")
                print(f"Status Code: {response.status_code}")
                print(f"Response: {response.text}")
 
            time.sleep(1)
 
        except requests.exceptions.ConnectionError as error:
            failed_files.append(filename)
            print(f"Connection aborted while uploading: {filename}")
            print(str(error))
 
        except requests.exceptions.Timeout as error:
            failed_files.append(filename)
            print(f"Timeout while uploading: {filename}")
            print(str(error))
 
        except Exception as error:
            failed_files.append(filename)
            print(f"Unexpected error while uploading: {filename}")
            print(str(error))
 
print("\nFiles Uploaded to ThingWorx:")
for file in uploaded_files:
    print(file)
 
print("\nFiles Failed / Skipped:")
for file in failed_files:
    print(file)