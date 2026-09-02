import os
import shutil

os.makedirs("a/dir1", exist_ok=True)
with open("a/dir1/file1", "w") as f: f.write("f1")
os.makedirs("b/dir1", exist_ok=True)
with open("b/dir1/file2", "w") as f: f.write("f2")

try:
    os.replace("b/dir1", "a/dir1")
    print("Replace success")
except Exception as e:
    print("Replace failed:", e)
