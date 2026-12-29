#!/usr/bin/env python3
import os
import sys
import json
import platform
import tarfile
import shutil
import hashlib
import tempfile
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

HOME = Path.home()
APPS_DIR = HOME / ".local/share/JetBrains/apps"
DOWNLOADS_CACHE = HOME / ".cache/jetbrains-downloads"
BIN_DIR = HOME / ".local/bin"
APPLICATIONS_DIR = HOME / ".local/share/applications"
TOOLBOX_DIR = HOME / ".local/share/JetBrains/Toolbox"
PLUGIN_DIR = Path(__file__).resolve().parent
ICONS_DIR = PLUGIN_DIR / "assets/icons"
# Key of the JetBrains releases API matching this machine's architecture
LINUX_DOWNLOAD_KEY = "linuxARM64" if platform.machine() in ("aarch64", "arm64") else "linux"

PRODUCTS = {
    "RR": {
        "id": "rustrover",
        "code": "RR",
        "name": "RustRover",
        "cmd": "rustrover",
        "glyph": "",
        "desc": "Dedicated Rust IDE",
        "bin_name": "rustrover.sh",
        "desktop_name": "RustRover",
        "categories": "Development;IDE;",
        "icon": "rustrover.svg"
    },
    "WS": {
        "id": "webstorm",
        "code": "WS",
        "name": "WebStorm",
        "cmd": "webstorm",
        "glyph": "",
        "desc": "JavaScript & TypeScript IDE",
        "bin_name": "webstorm.sh",
        "desktop_name": "WebStorm",
        "categories": "Development;IDE;WebDevelopment;",
        "icon": "webstorm.svg"
    },
    "PCP": {
        "id": "pycharm-p",
        "code": "PCP",
        "name": "PyCharm Professional",
        "cmd": "pycharm",
        "glyph": "",
        "desc": "Python IDE for developers",
        "bin_name": "pycharm.sh",
        "desktop_name": "PyCharm Professional",
        "categories": "Development;IDE;Python;",
        "icon": "pycharm-professional.svg"
    },
    "PCC": {
        "id": "pycharm-c",
        "code": "PCC",
        "name": "PyCharm Community",
        "cmd": "pycharm-ce",
        "glyph": "",
        "desc": "Free pure Python IDE",
        "bin_name": "pycharm.sh",
        "desktop_name": "PyCharm Community",
        "categories": "Development;IDE;Python;",
        "icon": "pycharm-community.svg"
    },
    "IIU": {
        "id": "idea-u",
        "code": "IIU",
        "name": "IntelliJ IDEA Ultimate",
        "cmd": "idea",
        "glyph": "",
        "desc": "Leading Java & Kotlin IDE",
        "bin_name": "idea.sh",
        "desktop_name": "IntelliJ IDEA Ultimate",
        "categories": "Development;IDE;",
        "icon": "idea-ultimate.svg"
    },
    "IIC": {
        "id": "idea-c",
        "code": "IIC",
        "name": "IntelliJ IDEA Community",
        "cmd": "idea-ce",
        "glyph": "",
        "desc": "Free Java & Kotlin IDE",
        "bin_name": "idea.sh",
        "desktop_name": "IntelliJ IDEA Community",
        "categories": "Development;IDE;",
        "icon": "idea-community.svg"
    },
    "CL": {
        "id": "clion",
        "code": "CL",
        "name": "CLion",
        "cmd": "clion",
        "glyph": "",
        "desc": "C and C++ IDE",
        "bin_name": "clion.sh",
        "desktop_name": "CLion",
        "categories": "Development;IDE;",
        "icon": "clion.svg"
    },
    "GO": {
        "id": "goland",
        "code": "GO",
        "name": "GoLand",
        "cmd": "goland",
        "glyph": "",
        "desc": "Ergonomic Go IDE",
        "bin_name": "goland.sh",
        "desktop_name": "GoLand",
        "categories": "Development;IDE;",
        "icon": "goland.svg"
    },
    "RD": {
        "id": "rider",
        "code": "RD",
        "name": "Rider",
        "cmd": "rider",
        "glyph": "",
        "desc": "Fast .NET & Game Dev IDE",
        "bin_name": "rider.sh",
        "desktop_name": "JetBrains Rider",
        "categories": "Development;IDE;",
        "icon": "rider.svg"
    },
    "DG": {
        "id": "datagrip",
        "code": "DG",
        "name": "DataGrip",
        "cmd": "datagrip",
        "glyph": "󰆼",
        "desc": "Database & SQL IDE",
        "bin_name": "datagrip.sh",
        "desktop_name": "DataGrip",
        "categories": "Development;IDE;Database;",
        "icon": "datagrip.svg"
    },
    "PS": {
        "id": "phpstorm",
        "code": "PS",
        "name": "PhpStorm",
        "cmd": "phpstorm",
        "glyph": "",
        "desc": "PHP & Web IDE",
        "bin_name": "phpstorm.sh",
        "desktop_name": "PhpStorm",
        "categories": "Development;IDE;PHP;",
        "icon": "phpstorm.svg"
    },
    "RM": {
        "id": "rubymine",
        "code": "RM",
        "name": "RubyMine",
        "cmd": "rubymine",
        "glyph": "",
        "desc": "Ruby & Rails IDE",
        "bin_name": "rubymine.sh",
        "desktop_name": "RubyMine",
        "categories": "Development;IDE;Ruby;",
        "icon": "rubymine.svg"
    },
    "FL": {
        "id": "fleet",
        "code": "FL",
        "name": "Fleet",
        "cmd": "fleet",
        "glyph": "󱂬",
        "desc": "Next-generation IDE by JetBrains",
        "bin_name": "fleet.sh",
        "desktop_name": "Fleet",
        "categories": "Development;IDE;",
        "icon": "fleet.svg"
    },
    "AI": {
        "id": "android-studio",
        "code": "AI",
        "name": "Android Studio",
        "cmd": "android-studio",
        "glyph": "",
        "desc": "Official Android IDE",
        "bin_name": "studio.sh",
        "desktop_name": "Android Studio",
        "categories": "Development;IDE;Android;",
        "icon": "android-studio.svg"
    },
    "DS": {
        "id": "dataspell",
        "code": "DS",
        "name": "DataSpell",
        "cmd": "dataspell",
        "glyph": "󰆼",
        "desc": "IDE for Data Scientists",
        "bin_name": "dataspell.sh",
        "desktop_name": "DataSpell",
        "categories": "Development;IDE;Science;",
        "icon": "dataspell.svg"
    },
    "QA": {
        "id": "aqua",
        "code": "QA",
        "name": "Aqua",
        "cmd": "aqua",
        "glyph": "",
        "desc": "Test Automation IDE",
        "bin_name": "aqua.sh",
        "desktop_name": "Aqua",
        "categories": "Development;IDE;",
        "icon": "aqua.svg"
    },
    "GW": {
        "id": "gateway",
        "code": "GW",
        "name": "JetBrains Gateway",
        "cmd": "gateway",
        "glyph": "󰒍",
        "desc": "Remote Development Gateway",
        "bin_name": "gateway.sh",
        "desktop_name": "JetBrains Gateway",
        "categories": "Development;IDE;",
        "icon": "gateway.svg"
    }
}

def get_product_svg(identifier):
    if not identifier:
        return ""
    val = str(identifier).strip().lower()

    aliases = {
        "rustrover": "rustrover.svg",
        "rr": "rustrover.svg",
        "webstorm": "webstorm.svg",
        "ws": "webstorm.svg",
        "idea": "idea.svg",
        "idea-u": "idea-ultimate.svg",
        "iiu": "idea-ultimate.svg",
        "idea-ultimate": "idea-ultimate.svg",
        "intellij-idea-ultimate": "idea-ultimate.svg",
        "intellij idea ultimate": "idea-ultimate.svg",
        "idea-c": "idea-community.svg",
        "iic": "idea-community.svg",
        "idea-community": "idea-community.svg",
        "intellij-idea-ce": "idea-community.svg",
        "intellij-idea-community": "idea-community.svg",
        "intellij idea community": "idea-community.svg",
        "pycharm": "pycharm.svg",
        "pycharm-p": "pycharm-professional.svg",
        "pcp": "pycharm-professional.svg",
        "pycharm-professional": "pycharm-professional.svg",
        "pycharm professional": "pycharm-professional.svg",
        "pycharm-c": "pycharm-community.svg",
        "pcc": "pycharm-community.svg",
        "pycharm-community": "pycharm-community.svg",
        "pycharm-ce": "pycharm-community.svg",
        "pycharm community": "pycharm-community.svg",
        "clion": "clion.svg",
        "cl": "clion.svg",
        "goland": "goland.svg",
        "go": "goland.svg",
        "rider": "rider.svg",
        "rd": "rider.svg",
        "datagrip": "datagrip.svg",
        "dg": "datagrip.svg",
        "phpstorm": "phpstorm.svg",
        "ps": "phpstorm.svg",
        "rubymine": "rubymine.svg",
        "rm": "rubymine.svg",
        "fleet": "fleet.svg",
        "fl": "fleet.svg",
        "android-studio": "android-studio.svg",
        "androidstudio": "android-studio.svg",
        "android": "android-studio.svg",
        "ai": "android-studio.svg",
        "dataspell": "dataspell.svg",
        "ds": "dataspell.svg",
        "aqua": "aqua.svg",
        "qa": "aqua.svg",
        "gateway": "gateway.svg",
        "gw": "gateway.svg",
        "toolbox": "toolbox.svg",
        "jetbrains": "jetbrains.svg",
    }

    if val in aliases:
        p = ICONS_DIR / aliases[val]
        if p.exists():
            return str(p)

    for k, v in aliases.items():
        if k in val:
            p = ICONS_DIR / v
            if p.exists():
                return str(p)

    fallback = ICONS_DIR / "jetbrains.svg"
    return str(fallback) if fallback.exists() else ""

def get_project_icon(ide_name, path_str):
    name_low = (ide_name or "").lower()
    path_low = (path_str or "").lower()
    p_path = Path(path_str)

    if "rust" in name_low: return get_product_svg("rustrover")
    if "webstorm" in name_low or "web" in name_low: return get_product_svg("webstorm")
    if "pycharm" in name_low or "python" in name_low: return get_product_svg("pycharm")
    if "clion" in name_low or "c++" in name_low or "cpp" in name_low: return get_product_svg("clion")
    if "goland" in name_low or "go" in name_low: return get_product_svg("goland")
    if "rider" in name_low: return get_product_svg("rider")
    if "datagrip" in name_low or "database" in name_low or "sql" in name_low: return get_product_svg("datagrip")
    if "phpstorm" in name_low or "php" in name_low: return get_product_svg("phpstorm")
    if "rubymine" in name_low or "ruby" in name_low: return get_product_svg("rubymine")
    if "fleet" in name_low: return get_product_svg("fleet")
    if "android" in name_low: return get_product_svg("android-studio")
    if "idea" in name_low or "intellij" in name_low: return get_product_svg("idea")

    if p_path.exists() and p_path.is_dir():
        if (p_path / "Cargo.toml").exists(): return get_product_svg("rustrover")
        if (p_path / "package.json").exists() or (p_path / "tsconfig.json").exists(): return get_product_svg("webstorm")
        if (p_path / "go.mod").exists(): return get_product_svg("goland")
        if (p_path / "CMakeLists.txt").exists(): return get_product_svg("clion")
        if (p_path / "requirements.txt").exists() or (p_path / "pyproject.toml").exists() or (p_path / "Pipfile").exists(): return get_product_svg("pycharm")
        if (p_path / "pom.xml").exists() or (p_path / "build.gradle").exists() or (p_path / "build.gradle.kts").exists(): return get_product_svg("idea")
        if (p_path / "Gemfile").exists(): return get_product_svg("rubymine")
        if (p_path / "composer.json").exists(): return get_product_svg("phpstorm")
        try:
            if list(p_path.glob("*.sln")) or list(p_path.glob("*.csproj")): return get_product_svg("rider")
        except Exception:
            pass

    return ""

def fetch_remote_releases():
    codes_str = ",".join(PRODUCTS.keys())
    url = f"https://data.services.jetbrains.com/products/releases?code={codes_str}&type=release&latest=true"
    releases = {}
    try:
        res = subprocess.run(["curl", "-4", "-s", "--max-time", "5", url], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0 and res.stdout:
            data = json.loads(res.stdout)
            for code, rel_list in data.items():
                if rel_list and len(rel_list) > 0:
                    rel = rel_list[0]
                    linux_dl = rel.get("downloads", {}).get(LINUX_DOWNLOAD_KEY, {})
                    releases[code] = {
                        "version": rel.get("version", ""),
                        "build": rel.get("build", ""),
                        "download_url": linux_dl.get("link", ""),
                        "checksum_url": linux_dl.get("checksumLink", ""),
                        "size": linux_dl.get("size", 0)
                    }
    except Exception:
        pass
    return releases

def detect_installed():
    installed = []

    # 1. Check standalone apps directory ~/.local/share/JetBrains/apps/
    if APPS_DIR.exists():
        for d in APPS_DIR.iterdir():
            if d.is_dir() and not d.is_symlink():
                bin_dir = d / "bin"
                if bin_dir.exists():
                    for code, p in PRODUCTS.items():
                        sh_file = bin_dir / p["bin_name"]
                        if sh_file.exists():
                            ver = ""
                            build = ""
                            pinfo = d / "product-info.json"
                            if pinfo.exists():
                                try:
                                    with open(pinfo) as pf:
                                        pdata = json.load(pf)
                                        ver = pdata.get("version", "")
                                        build = pdata.get("buildNumber", "")
                                except Exception:
                                    pass

                            icon_path = get_product_svg(p["id"]) or get_product_svg(code)
                            if not icon_path:
                                for ico in bin_dir.glob("*.svg"):
                                    icon_path = str(ico)
                                    break
                            if not icon_path:
                                for ico in bin_dir.glob("*.png"):
                                    icon_path = str(ico)
                                    break

                            cmd_path = BIN_DIR / p["cmd"]
                            installed.append({
                                "code": code,
                                "id": p["id"],
                                "name": p["name"],
                                "version": ver or d.name.split("-")[-1],
                                "build": build,
                                "glyph": p["glyph"],
                                "desc": p["desc"],
                                "installLocation": str(d),
                                "launchCommand": str(cmd_path) if cmd_path.exists() else str(sh_file),
                                "iconPath": icon_path,
                                "isStandalone": True
                            })
                            break

    # 2. Check Toolbox state.json if present
    toolbox_state = TOOLBOX_DIR / "state.json"
    if toolbox_state.exists():
        try:
            with open(toolbox_state) as tf:
                tdata = json.load(tf)
                for t in tdata.get("tools", []):
                    tid = str(t.get("toolId", t.get("id", ""))).lower()
                    if not any(it["id"] == tid for it in installed):
                        dname = t.get("displayName", t.get("name", tid))
                        matched_p = None
                        for code, p in PRODUCTS.items():
                            if p["id"] == tid or p["cmd"] == tid or p["name"].lower() == dname.lower():
                                matched_p = p
                                break
                        glyph = matched_p["glyph"] if matched_p else ""
                        code_val = matched_p["code"] if matched_p else tid.upper()
                        icon_path = get_product_svg(tid) or get_product_svg(code_val) or t.get("iconPath", "")
                        installed.append({
                            "code": code_val,
                            "id": tid,
                            "name": dname,
                            "version": t.get("displayVersion", ""),
                            "build": t.get("buildNumber", ""),
                            "glyph": glyph,
                            "desc": matched_p["desc"] if matched_p else "JetBrains IDE",
                            "installLocation": t.get("installLocation", ""),
                            "launchCommand": t.get("launchCommand", t.get("installLocation", "")),
                            "iconPath": icon_path,
                            "isStandalone": False
                        })
        except Exception:
            pass

    # 3. Check ~/.local/bin/ wrappers
    for code, p in PRODUCTS.items():
        cmd_file = BIN_DIR / p["cmd"]
        if cmd_file.exists() and not any(it["id"] == p["id"] for it in installed):
            installed.append({
                "code": code,
                "id": p["id"],
                "name": p["name"],
                "version": "",
                "build": "",
                "glyph": p["glyph"],
                "desc": p["desc"],
                "installLocation": str(cmd_file),
                "launchCommand": str(cmd_file),
                "iconPath": get_product_svg(p["id"]) or get_product_svg(code),
                "isStandalone": True
            })

    return installed

def detect_recent_projects():
    recent = []
    seen = set()
    config_dir = HOME / ".config/JetBrains"
    if config_dir.exists():
        for r_xml in config_dir.glob("*/options/recentProjects.xml"):
            try:
                tree = ET.parse(r_xml)
                root = tree.getroot()
                ide_name = r_xml.parent.parent.name
                for entry in root.findall(".//map/entry"):
                    key = entry.get("key", "")
                    if key and key not in seen:
                        resolved = key.replace("$USER_HOME$", str(HOME))
                        if os.path.exists(resolved):
                            seen.add(key)
                            proj_icon = get_project_icon(ide_name, resolved)
                            recent.append({
                                "name": os.path.basename(resolved.rstrip("/")),
                                "path": resolved,
                                "ide": ide_name,
                                "glyph": "",
                                "iconPath": proj_icon
                            })
            except Exception:
                pass

    if len(recent) < 6:
        dev_folders = ["Projects", "Development", "dev", "code", "workspace", "Repositories", "src"]
        for df in dev_folders:
            df_path = HOME / df
            if df_path.exists() and df_path.is_dir():
                for sub in df_path.iterdir():
                    if sub.is_dir() and not sub.name.startswith("."):
                        if (sub / ".git").exists() or (sub / ".idea").exists() or (sub / "package.json").exists() or (sub / "Cargo.toml").exists() or (sub / "go.mod").exists():
                            if str(sub) not in seen:
                                seen.add(str(sub))
                                proj_icon = get_project_icon("Project", str(sub))
                                recent.append({
                                    "name": sub.name,
                                    "path": str(sub),
                                    "ide": "Project",
                                    "glyph": "",
                                    "iconPath": proj_icon
                                })
    return recent[:8]

def get_status():
    installed_list = detect_installed()
    remote_releases = fetch_remote_releases()
    recent = detect_recent_projects()

    catalog = []
    for code, p in PRODUCTS.items():
        rel = remote_releases.get(code, {})
        remote_ver = rel.get("version", "")
        inst_item = next((it for it in installed_list if it["code"] == code or it["id"] == p["id"]), None)

        has_update = False
        inst_ver = inst_item["version"] if inst_item else ""
        if inst_item and remote_ver and inst_ver and remote_ver != inst_ver:
            has_update = True

        catalog.append({
            "code": code,
            "id": p["id"],
            "name": p["name"],
            "cmd": p["cmd"],
            "glyph": p["glyph"],
            "desc": p["desc"],
            "iconPath": get_product_svg(p["id"]) or get_product_svg(code),
            "installed": inst_item is not None,
            "installedVersion": inst_ver,
            "installedLocation": inst_item["installLocation"] if inst_item else "",
            "latestVersion": remote_ver,
            "hasUpdate": has_update,
            "downloadUrl": rel.get("download_url", "")
        })

    return {
        "ok": True,
        "installedTools": installed_list,
        "catalog": catalog,
        "recentProjects": recent,
        "statusText": f"{len(installed_list)} IDEs installed" if installed_list else "No IDEs installed"
    }

def install_product(code):
    code = code.upper()
    p = PRODUCTS.get(code)
    if not p:
        print(json.dumps({"ok": False, "error": f"Unknown product code: {code}"}))
        return

    print(json.dumps({"type": "progress", "percent": 5, "message": f"Fetching download info for {p['name']}..."}), flush=True)
    releases = fetch_remote_releases()
    rel = releases.get(code)
    if not rel or not rel.get("download_url"):
        print(json.dumps({"ok": False, "error": f"No download available for {p['name']}"}), flush=True)
        return

    url = rel["download_url"]
    version = rel.get("version", "latest")
    checksum_url = rel.get("checksum_url")
    
    if not checksum_url:
        print(json.dumps({"ok": False, "error": f"No checksum available for {p['name']}, aborting installation."}), flush=True)
        return

    DOWNLOADS_CACHE.mkdir(parents=True, exist_ok=True)
    APPS_DIR.mkdir(parents=True, exist_ok=True)
    BIN_DIR.mkdir(parents=True, exist_ok=True)
    APPLICATIONS_DIR.mkdir(parents=True, exist_ok=True)

    try:
        with tempfile.TemporaryDirectory(dir=str(DOWNLOADS_CACHE)) as dl_tmpdir:
            archive_path = Path(dl_tmpdir) / "archive.tar.gz"

            print(json.dumps({"type": "progress", "percent": 20, "message": f"Downloading {p['name']} {version}..."}), flush=True)
            subprocess.run(["curl", "-4", "-L", "-o", str(archive_path), url, "--silent", "--show-error"], check=True)

            print(json.dumps({"type": "progress", "percent": 40, "message": "Downloading checksum..."}), flush=True)
            res = subprocess.run(["curl", "-4", "-s", "-L", checksum_url], capture_output=True, text=True, check=True)
            expected_hash = res.stdout.split()[0].strip()

            print(json.dumps({"type": "progress", "percent": 50, "message": "Verifying checksum..."}), flush=True)
            sha256_hash = hashlib.sha256()
            with open(archive_path, "rb") as f:
                for byte_block in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(byte_block)
            actual_hash = sha256_hash.hexdigest()

            if actual_hash != expected_hash:
                print(json.dumps({"ok": False, "error": f"Checksum verification failed. Expected {expected_hash}, got {actual_hash}"}), flush=True)
                return

            print(json.dumps({"type": "progress", "percent": 75, "message": f"Extracting {p['name']}..."}), flush=True)

            target_dir = APPS_DIR / f"{p['id']}-{version}"
            
            with tempfile.TemporaryDirectory(dir=str(APPS_DIR)) as ext_tmpdir:
                ext_subdir = Path(ext_tmpdir) / "extracted"
                ext_subdir.mkdir()
                
                with tarfile.open(archive_path, "r:gz") as tar:
                    def safe_members():
                        for m in tar:
                            if m.name.startswith("/") or ".." in m.name.split("/"):
                                raise Exception(f"Unsafe path traversal detected: {m.name}")
                            parts = m.name.split("/", 1)
                            if len(parts) == 2 and parts[1]:
                                m.name = parts[1]
                                yield m
                    tar.extractall(path=str(ext_subdir), members=safe_members(), filter='data')
                
                if target_dir.exists():
                    shutil.rmtree(target_dir)
                os.replace(str(ext_subdir), target_dir)

    except Exception as e:
        print(json.dumps({"ok": False, "error": f"Process failed: {e}"}), flush=True)
        return

    # Clean previous versions of this product
    for old_d in APPS_DIR.glob(f"{p['id']}-*"):
        if old_d != target_dir and old_d.is_dir():
            shutil.rmtree(old_d)

    # Symlink binary into ~/.local/bin/
    bin_target = target_dir / "bin" / p["bin_name"]
    if bin_target.exists():
        bin_target.chmod(0o755)
        cmd_symlink = BIN_DIR / p["cmd"]
        if cmd_symlink.exists() or cmd_symlink.is_symlink():
            cmd_symlink.unlink()
        cmd_symlink.symlink_to(bin_target)

    # Find icon for .desktop file
    icon_path = get_product_svg(p["id"]) or ""
    if not icon_path:
        for ico in (target_dir / "bin").glob("*.svg"):
            icon_path = str(ico)
            break
    if not icon_path:
        for ico in (target_dir / "bin").glob("*.png"):
            icon_path = str(ico)
            break

    # Create .desktop file
    desktop_file = APPLICATIONS_DIR / f"jetbrains-{p['id']}.desktop"
    desktop_content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name={p['desktop_name']}
Icon={icon_path or 'jetbrains-toolbox'}
Exec={BIN_DIR / p['cmd']} %f
Comment={p['desc']}
Categories={p['categories']}
Terminal=false
StartupWMClass=jetbrains-{p['id']}
"""
    with open(desktop_file, "w") as df:
        df.write(desktop_content)
    desktop_file.chmod(0o755)

    print(json.dumps({"type": "progress", "percent": 100, "message": f"{p['name']} installed successfully!"}), flush=True)
    print(json.dumps({"ok": True, "action": "install", "product": p["name"], "version": version}), flush=True)

def uninstall_product(code):
    code = code.upper()
    p = PRODUCTS.get(code)
    if not p:
        print(json.dumps({"ok": False, "error": f"Unknown product code: {code}"}))
        return

    # Remove dirs in APPS_DIR
    if APPS_DIR.exists():
        for d in APPS_DIR.glob(f"{p['id']}*"):
            if d.is_symlink():
                d.unlink()
            elif d.is_dir():
                shutil.rmtree(d)

    # Remove cmd
    cmd_file = BIN_DIR / p["cmd"]
    if cmd_file.exists() or cmd_file.is_symlink():
        cmd_file.unlink()

    # Remove desktop file
    desktop_file = APPLICATIONS_DIR / f"jetbrains-{p['id']}.desktop"
    if desktop_file.exists():
        desktop_file.unlink()

    print(json.dumps({"ok": True, "action": "uninstall", "product": p["name"]}), flush=True)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        if cmd == "install" and len(sys.argv) > 2:
            install_product(sys.argv[2])
        elif cmd == "uninstall" and len(sys.argv) > 2:
            uninstall_product(sys.argv[2])
        elif cmd == "status":
            print(json.dumps(get_status()))
        else:
            print(json.dumps(get_status()))
    else:
        print(json.dumps(get_status()))
