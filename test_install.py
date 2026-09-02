import os
import json
import tarfile
import shutil
import subprocess
from pathlib import Path
import tempfile
import hashlib

HOME = Path.home()
APPS_DIR = HOME / ".local/share/JetBrains/apps"
DOWNLOADS_CACHE = HOME / ".cache/jetbrains-downloads"

p = {"name": "TestIDE", "id": "testide"}
version = "1.0"
url = "https://raw.githubusercontent.com/python/cpython/main/README.rst"
checksum_url = None

DOWNLOADS_CACHE.mkdir(parents=True, exist_ok=True)
APPS_DIR.mkdir(parents=True, exist_ok=True)

# Just make a dummy tarfile
dummy_tar = "dummy.tar.gz"
with tarfile.open(dummy_tar, "w:gz") as tar:
    with open("dummy.txt", "w") as f: f.write("hello")
    tar.add("dummy.txt", arcname="testide-1.0/dummy.txt")

# mock download url
url = "file://" + os.path.abspath(dummy_tar)

print(json.dumps({"type": "progress", "percent": 20, "message": f"Downloading {p['name']} {version}..."}), flush=True)

fd, tmp_archive = tempfile.mkstemp(dir=str(DOWNLOADS_CACHE), suffix=".tar.gz")
os.close(fd)
archive_path = Path(tmp_archive)

try:
    subprocess.run(["curl", "-4", "-L", "-o", str(archive_path), url, "--silent", "--show-error"], check=True)
    if checksum_url:
        pass
    
    print(json.dumps({"type": "progress", "percent": 75, "message": f"Extracting {p['name']}..."}), flush=True)
    
    target_dir = APPS_DIR / f"{p['id']}-{version}"
    extract_tmpdir = tempfile.mkdtemp(dir=str(APPS_DIR))
    
    try:
        with tarfile.open(archive_path, "r:gz") as tar:
            def safe_members():
                for m in tar.getmembers():
                    if m.name.startswith("/") or ".." in m.name.split("/"):
                        raise Exception(f"Unsafe path traversal detected: {m.name}")
                    parts = m.name.split("/", 1)
                    if len(parts) == 2 and parts[1]:
                        m.name = parts[1]
                        yield m
            tar.extractall(path=extract_tmpdir, members=safe_members(), filter='data')
            
        if target_dir.exists():
            shutil.rmtree(target_dir)
        os.replace(extract_tmpdir, target_dir)
        
    except Exception as e:
        shutil.rmtree(extract_tmpdir, ignore_errors=True)
        print(json.dumps({"ok": False, "error": f"Extraction failed: {e}"}), flush=True)

except Exception as e:
    print(json.dumps({"ok": False, "error": f"Process failed: {e}"}), flush=True)
finally:
    archive_path.unlink(missing_ok=True)

print("Target dir contains:", os.listdir(target_dir))
