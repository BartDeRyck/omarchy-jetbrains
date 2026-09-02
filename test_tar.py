import tarfile
import os

# Create a dummy tar
with tarfile.open("dummy.tar.gz", "w:gz") as tar:
    with open("dummy.txt", "w") as f:
        f.write("hello")
    tar.add("dummy.txt", arcname="topdir/dummy.txt")

def extract_safe(tar_path, dest_dir):
    with tarfile.open(tar_path, "r:gz") as tar:
        def members():
            for m in tar.getmembers():
                if m.name.startswith("/") or ".." in m.name.split("/"):
                    raise Exception(f"Unsafe path traversal detected: {m.name}")
                parts = m.name.split("/", 1)
                if len(parts) == 2 and parts[1]:
                    m.name = parts[1]
                    yield m
        
        # pass filter='data' explicitly
        tar.extractall(path=dest_dir, members=members(), filter='data')

os.makedirs("dest", exist_ok=True)
extract_safe("dummy.tar.gz", "dest")
print(os.path.exists("dest/dummy.txt"))
