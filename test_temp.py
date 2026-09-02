import tempfile
import os

os.makedirs("test_apps", exist_ok=True)
with tempfile.TemporaryDirectory(dir="test_apps") as td:
    print("Inside:", td)
    os.replace(td, "my_new_dir")

print("my_new_dir exists:", os.path.exists("my_new_dir"))
import shutil
shutil.rmtree("my_new_dir")
