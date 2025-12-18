import zipfile
import os
import shutil

class ExtensionExtractor:
    def __init__(self):
        self.base_temp_path = os.path.join(os.getcwd(), "temp")
        if not os.path.exists(self.base_temp_path):
            os.makedirs(self.base_temp_path)

    def extract(self, file_path):
        try:
            # Create a clean folder name from the file name
            folder_name = os.path.basename(file_path).replace(".", "_")
            extract_dest = os.path.join(self.base_temp_path, folder_name)

            # Clean up if it already exists
            if os.path.exists(extract_dest):
                shutil.rmtree(extract_dest)
            os.makedirs(extract_dest)

            # Unzip
            with zipfile.ZipFile(file_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dest)
            
            return extract_dest
        except Exception as e:
            print(f"Extraction Error: {e}")
            return None
