#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Minecraft Launcher Offline v4.3
- Sin ventana de CMD al lanzar sesiones
- Multisesion con log en tiempo real
- Diagnostico de errores mejorado
- Mod Packs predefinidos
- Skins personalizadas
- Soporte Forge/Fabric
"""

import os
import sys
import json
import time
import hashlib
import zipfile
import shutil
import subprocess
import threading
import urllib.request
import urllib.error
import urllib.parse
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext

try:
    from PIL import Image, ImageTk
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

# ============================================================
# CONFIGURACION
# ============================================================
LAUNCHER_DIR = os.path.join(os.path.expanduser("~"), ".mc_launcher_py")
MINECRAFT_DIR = os.path.join(LAUNCHER_DIR, ".minecraft")
SKINS_DIR = os.path.join(LAUNCHER_DIR, "skins")
ASSETS_DIR = os.path.join(MINECRAFT_DIR, "assets")
LIBRARIES_DIR = os.path.join(MINECRAFT_DIR, "libraries")
VERSIONS_DIR = os.path.join(MINECRAFT_DIR, "versions")
NATIVES_DIR = os.path.join(LAUNCHER_DIR, "natives")
LOG_FILE = os.path.join(LAUNCHER_DIR, "launcher.log")
SESSIONS_DIR = os.path.join(LAUNCHER_DIR, "sessions")

MOJANG_VERSIONS_URL = "https://launchermeta.mojang.com/mc/game/version_manifest.json"
MOJANG_RESOURCES = "https://resources.download.minecraft.net"
FORGE_MAVEN = "https://maven.minecraftforge.net"
FABRIC_MAVEN = "https://maven.fabricmc.net"
MODRINTH_API = "https://api.modrinth.com/v2"

# ============================================================
# MOD PACKS PREDEFINIDOS
# ============================================================
MOD_PACKS = {
    "Ninguno": {
        "description": "Sin mods adicionales",
        "loader": "Vanilla",
        "version": None,
        "mods": []
    },
    "Survival+ (Fabric 1.20.1)": {
        "description": "Mods esenciales para survival: rendimiento, mapa, info de bloques",
        "loader": "Fabric",
        "version": "1.20.1",
        "mods": [
            {"name": "Sodium", "id": "sodium", "filename": "sodium-fabric-mc1.20.1-0.5.3.jar"},
            {"name": "Iris Shaders", "id": "iris", "filename": "iris-mc1.20.1-1.6.10.jar"},
            {"name": "JourneyMap", "id": "journeymap", "filename": "journeymap-1.20.1-5.9.18-fabric.jar"},
            {"name": "Jade", "id": "jade", "filename": "Jade-1.20.1-fabric-11.6.3.jar"},
            {"name": "AppleSkin", "id": "appleskin", "filename": "appleskin-fabric-mc1.20.1-2.5.1.jar"},
            {"name": "EMI", "id": "emi", "filename": "emi-1.0.19+1.20.1+fabric.jar"},
            {"name": "Lithium", "id": "lithium", "filename": "lithium-fabric-mc1.20.1-0.11.2.jar"},
            {"name": "FerriteCore", "id": "ferrite-core", "filename": "ferritecore-6.0.1-fabric.jar"},
        ]
    },
    "PvP Optimizado (Fabric 1.20.1)": {
        "description": "Maximo rendimiento para PvP: sin niebla, optimizaciones",
        "loader": "Fabric",
        "version": "1.20.1",
        "mods": [
            {"name": "Sodium", "id": "sodium", "filename": "sodium-fabric-mc1.20.1-0.5.3.jar"},
            {"name": "Lithium", "id": "lithium", "filename": "lithium-fabric-mc1.20.1-0.11.2.jar"},
            {"name": "ImmediatelyFast", "id": "immediatelyfast", "filename": "ImmediatelyFast-1.2.8+1.20.1.jar"},
            {"name": "FerriteCore", "id": "ferrite-core", "filename": "ferritecore-6.0.1-fabric.jar"},
            {"name": "NoFog", "id": "nofog", "filename": "NoFog-1.3.4_1.16.5-1.20.1.jar"},
            {"name": "Starlight", "id": "starlight", "filename": "starlight-1.1.2+fabric.dbc156f.jar"},
            {"name": "EntityCulling", "id": "entityculling", "filename": "entityculling-fabric-1.6.2-mc1.20.1.jar"},
            {"name": "Mod Menu", "id": "modmenu", "filename": "modmenu-7.2.2.jar"},
        ]
    },
    "Tecnico (Forge 1.20.1)": {
        "description": "Mods tecnicos: Create, JEI, almacenamiento avanzado",
        "loader": "Forge",
        "version": "1.20.1",
        "mods": [
            {"name": "JEI", "id": "jei", "filename": "jei-1.20.1-forge-15.2.0.27.jar"},
            {"name": "Create", "id": "create", "filename": "create-1.20.1-0.5.1.f.jar"},
            {"name": "Applied Energistics 2", "id": "ae2", "filename": "appliedenergistics2-forge-15.0.18.jar"},
            {"name": "Mekanism", "id": "mekanism", "filename": "Mekanism-1.20.1-10.4.5.19.jar"},
            {"name": "JourneyMap", "id": "journeymap", "filename": "journeymap-1.20.1-5.9.18-forge.jar"},
            {"name": "Just Enough Resources", "id": "jeresources", "filename": "JustEnoughResources-1.20.1-1.4.0.247.jar"},
        ]
    },
    "Survival+ (Fabric 1.21)": {
        "description": "Mods esenciales para survival en 1.21",
        "loader": "Fabric",
        "version": "1.21",
        "mods": [
            {"name": "Sodium", "id": "sodium", "filename": "sodium-fabric-0.5.11+mc1.21.jar"},
            {"name": "Iris Shaders", "id": "iris", "filename": "iris-1.7.3+mc1.21.jar"},
            {"name": "Lithium", "id": "lithium", "filename": "lithium-fabric-mc1.21-0.12.7.jar"},
            {"name": "AppleSkin", "id": "appleskin", "filename": "appleskin-fabric-mc1.21-3.0.2.jar"},
            {"name": "Jade", "id": "jade", "filename": "Jade-1.21-fabric-14.2.4.jar"},
            {"name": "FerriteCore", "id": "ferrite-core", "filename": "ferritecore-7.0.0-fabric.jar"},
            {"name": "Mod Menu", "id": "modmenu", "filename": "modmenu-11.0.1.jar"},
        ]
    },
}

# ============================================================
# FUNCIONES UTILITARIAS
# ============================================================
def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def log(msg):
    timestamp = time.strftime("%H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line)
    ensure_dir(LAUNCHER_DIR)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def download_file(url, dest, timeout=30, progress_callback=None):
    ensure_dir(os.path.dirname(dest))
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MCLauncher/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            total_size = int(response.headers.get('Content-Length', 0))
            downloaded = 0
            chunk_size = 8192
            with open(dest, "wb") as f:
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)
                    if progress_callback and total_size > 0:
                        progress_callback(downloaded, total_size)
        return True
    except Exception as e:
        log(f"Error descargando {url}: {e}")
        return False

def download_json(url, timeout=30):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MCLauncher/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except Exception as e:
        log(f"Error descargando JSON {url}: {e}")
        return None

def sha1_file(path):
    try:
        h = hashlib.sha1()
        with open(path, "rb") as f:
            while True:
                data = f.read(65536)
                if not data:
                    break
                h.update(data)
        return h.hexdigest()
    except:
        return ""

def find_java():
    java_path = shutil.which("java")
    if java_path:
        return java_path
    common_paths = [
        r"C:\Program Files\Java",
        r"C:\Program Files\Eclipse Adoptium",
        r"C:\Program Files\BellSoft",
        r"C:\Program Files\Microsoft",
        r"C:\Program Files (x86)\Java",
    ]
    for base in common_paths:
        if not os.path.exists(base):
            continue
        for root, dirs, files in os.walk(base):
            if "java.exe" in files:
                return os.path.join(root, "java.exe")
    return None

def get_offline_uuid(username):
    data = ("OfflinePlayer:" + username).encode("utf-8")
    hash_obj = hashlib.md5(data)
    digest = bytearray(hash_obj.digest())
    digest[6] &= 0x0f
    digest[6] |= 0x30
    digest[8] &= 0x3f
    digest[8] |= 0x80
    uuid_str = ""
    for i, b in enumerate(digest):
        uuid_str += f"{b:02x}"
        if i in [3, 5, 7, 9]:
            uuid_str += "-"
    return uuid_str

# ============================================================
# LOGGER
# ============================================================
class Logger:
    def __init__(self, text_widget):
        self.text_widget = text_widget
        ensure_dir(LAUNCHER_DIR)

    def log(self, msg):
        timestamp = time.strftime("%H:%M:%S")
        line = f"[{timestamp}] {msg}"
        print(line)
        try:
            self.text_widget.insert(tk.END, line + "\n")
            self.text_widget.see(tk.END)
        except:
            pass
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")

# ============================================================
# MODRINTH API
# ============================================================
def get_modrinth_download_url(project_id, game_version, loader):
    url = f"{MODRINTH_API}/project/{project_id}/version"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "MCLauncher/1.0"})
        with urllib.request.urlopen(req, timeout=15) as response:
            versions = json.loads(response.read().decode("utf-8"))
        for ver in versions:
            if game_version in ver.get("game_versions", []) and loader.lower() in ver.get("loaders", []):
                files = ver.get("files", [])
                for file_info in files:
                    if file_info.get("primary", False) or len(files) == 1:
                        return file_info.get("url"), file_info.get("filename", "mod.jar")
        return None, None
    except Exception as e:
        log(f"Error buscando mod {project_id} en Modrinth: {e}")
        return None, None

def download_mod_from_modrinth(project_id, game_version, loader, dest_dir, logger=None):
    url, filename = get_modrinth_download_url(project_id, game_version, loader)
    if not url:
        if logger:
            logger.log(f"  No se encontro version compatible para {project_id}")
        return False
    dest = os.path.join(dest_dir, filename)
    if os.path.exists(dest):
        if logger:
            logger.log(f"  {filename} ya existe")
        return True
    if logger:
        logger.log(f"  Descargando {filename}...")
    success = download_file(url, dest, timeout=60)
    if success and logger:
        logger.log(f"  {filename} descargado")
    elif not success and logger:
        logger.log(f"  ERROR descargando {filename}")
    return success

# ============================================================
# VERSIONES MINECRAFT
# ============================================================
def get_version_manifest():
    manifest_path = os.path.join(LAUNCHER_DIR, "version_manifest.json")
    if os.path.exists(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    data = download_json(MOJANG_VERSIONS_URL, timeout=30)
    if data:
        ensure_dir(LAUNCHER_DIR)
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(data, f)
    return data

def get_version_json(version_id):
    manifest = get_version_manifest()
    if not manifest:
        return None
    version_url = None
    for v in manifest.get("versions", []):
        if v["id"] == version_id:
            version_url = v["url"]
            break
    if not version_url:
        return None
    version_path = os.path.join(VERSIONS_DIR, version_id, f"{version_id}.json")
    if os.path.exists(version_path):
        try:
            with open(version_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    data = download_json(version_url, timeout=30)
    if data:
        ensure_dir(os.path.dirname(version_path))
        with open(version_path, "w", encoding="utf-8") as f:
            json.dump(data, f)
    return data

# ============================================================
# FORGE
# ============================================================
def install_forge(version_id, logger=None):
    forge_version = f"{version_id}-47.2.0" if version_id == "1.20.1" else f"{version_id}-latest"
    installer_name = f"forge-{forge_version}-installer.jar"
    installer_url = f"{FORGE_MAVEN}/net/minecraftforge/forge/{forge_version}/{installer_name}"
    installer_path = os.path.join(LAUNCHER_DIR, installer_name)
    forge_profile = os.path.join(VERSIONS_DIR, f"forge-{forge_version}", f"forge-{forge_version}.json")
    if os.path.exists(forge_profile):
        if logger:
            logger.log("Forge ya instalado")
        return True
    if logger:
        logger.log(f"Descargando Forge installer...")
    if not download_file(installer_url, installer_path, timeout=120):
        if logger:
            logger.log("ERROR: No se pudo descargar Forge")
        return False
    java = find_java()
    if not java:
        if logger:
            logger.log("ERROR: Java no encontrado")
        return False
    if logger:
        logger.log("Ejecutando Forge installer...")
    try:
        cmd = [java, "-jar", installer_path, "--installClient", MINECRAFT_DIR]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if proc.returncode != 0:
            if logger:
                logger.log(f"ERROR Forge: {proc.stderr}")
            return False
        if logger:
            logger.log("Forge instalado correctamente")
        return True
    except Exception as e:
        if logger:
            logger.log(f"ERROR instalando Forge: {e}")
        return False

# ============================================================
# FABRIC
# ============================================================
def install_fabric(version_id, logger=None):
    fabric_version = f"fabric-loader-0.15.7-{version_id}"
    profile_dir = os.path.join(VERSIONS_DIR, fabric_version)
    profile_json = os.path.join(profile_dir, f"{fabric_version}.json")
    if os.path.exists(profile_json):
        if logger:
            logger.log("Fabric ya instalado")
        return True
    if logger:
        logger.log(f"Descargando perfil de Fabric...")
    meta_url = f"{FABRIC_MAVEN}/net/fabricmc/fabric-loader/maven-metadata.xml"
    try:
        req = urllib.request.Request(meta_url, headers={"User-Agent": "MCLauncher/1.0"})
        with urllib.request.urlopen(req, timeout=15) as response:
            xml_data = response.read().decode("utf-8")
        import re
        versions = re.findall(r'<version>([^<]+)</version>', xml_data)
        if versions:
            loader_version = versions[-1]
        else:
            loader_version = "0.15.7"
    except:
        loader_version = "0.15.7"
    profile_url = f"{FABRIC_MAVEN}/net/fabricmc/fabric-loader/{loader_version}/fabric-loader-{loader_version}.json"
    profile_data = download_json(profile_url, timeout=30)
    if not profile_data:
        if logger:
            logger.log("ERROR: No se pudo descargar perfil de Fabric")
        return False
    ensure_dir(profile_dir)
    with open(profile_json, "w", encoding="utf-8") as f:
        json.dump(profile_data, f)
    if logger:
        logger.log("Fabric instalado correctamente")
    return True

# ============================================================
# LIBRERIAS Y ASSETS
# ============================================================
def download_libraries(version_json, logger=None):
    libs = version_json.get("libraries", [])
    total = len(libs)
    for i, lib in enumerate(libs):
        rules = lib.get("rules", [])
        if rules:
            allowed = False
            for rule in rules:
                action = rule.get("action", "allow")
                os_name = rule.get("os", {}).get("name", "")
                if action == "allow" and (not os_name or os_name == "windows"):
                    allowed = True
                elif action == "disallow" and os_name == "windows":
                    allowed = False
            if not allowed:
                continue
        artifact = lib.get("downloads", {}).get("artifact")
        if artifact:
            path = artifact.get("path", "")
            url = artifact.get("url", "")
            sha1 = artifact.get("sha1", "")
            if not url:
                continue
            dest = os.path.join(LIBRARIES_DIR, path)
            if os.path.exists(dest):
                if sha1 and sha1_file(dest) == sha1:
                    continue
            if logger and i % 20 == 0:
                logger.log(f"Librerias {i}/{total}...")
            download_file(url, dest, timeout=30)
        classifiers = lib.get("downloads", {}).get("classifiers", {})
        for key, artifact_info in classifiers.items():
            if "windows" in key or "natives" in key:
                path = artifact_info.get("path", "")
                url = artifact_info.get("url", "")
                if url:
                    dest = os.path.join(LIBRARIES_DIR, path)
                    if not os.path.exists(dest):
                        download_file(url, dest, timeout=30)
    if logger:
        logger.log("Librerias listas")

def download_assets(version_json, logger=None):
    asset_index_info = version_json.get("assetIndex", {})
    index_url = asset_index_info.get("url", "")
    index_id = asset_index_info.get("id", "")
    if not index_url:
        return
    index_path = os.path.join(ASSETS_DIR, "indexes", f"{index_id}.json")
    ensure_dir(os.path.dirname(index_path))
    if not os.path.exists(index_path):
        download_file(index_url, index_path, timeout=30)
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            index_data = json.load(f)
    except:
        if logger:
            logger.log("ERROR: No se pudo leer asset index")
        return
    objects = index_data.get("objects", {})
    total = len(objects)
    downloaded_count = 0
    checked = 0
    if logger:
        logger.log(f"Verificando {total} assets...")
    for name, info in objects.items():
        checked += 1
        hash_val = info.get("hash", "")
        if not hash_val:
            continue
        subdir = hash_val[:2]
        dest = os.path.join(ASSETS_DIR, "objects", subdir, hash_val)
        if os.path.exists(dest):
            continue
        ensure_dir(os.path.dirname(dest))
        url = f"{MOJANG_RESOURCES}/{subdir}/{hash_val}"
        if download_file(url, dest, timeout=10):
            downloaded_count += 1
        if logger and checked % 100 == 0:
            logger.log(f"  Assets {checked}/{total} ({downloaded_count} nuevos)")
    if logger:
        logger.log(f"Assets listos ({downloaded_count} descargados)")

def extract_natives(version_json, version_id, logger=None):
    natives_dir = os.path.join(NATIVES_DIR, version_id)
    ensure_dir(natives_dir)
    libs = version_json.get("libraries", [])
    for lib in libs:
        downloads = lib.get("downloads", {})
        classifiers = downloads.get("classifiers", {})
        for key, artifact_info in classifiers.items():
            if "natives-windows" in key:
                path = artifact_info.get("path", "")
                jar_path = os.path.join(LIBRARIES_DIR, path)
                if os.path.exists(jar_path):
                    try:
                        with zipfile.ZipFile(jar_path, "r") as z:
                            for name in z.namelist():
                                if name.endswith(".dll") or name.endswith(".so") or name.endswith(".dylib"):
                                    z.extract(name, natives_dir)
                    except Exception as e:
                        if logger:
                            logger.log(f"Error extrayendo nativas: {e}")
    return natives_dir

def build_classpath(version_json, version_id):
    cp = []
    libs = version_json.get("libraries", [])
    for lib in libs:
        rules = lib.get("rules", [])
        if rules:
            allowed = False
            for rule in rules:
                action = rule.get("action", "allow")
                os_name = rule.get("os", {}).get("name", "")
                if action == "allow" and (not os_name or os_name == "windows"):
                    allowed = True
                elif action == "disallow" and os_name == "windows":
                    allowed = False
            if not allowed:
                continue
        artifact = lib.get("downloads", {}).get("artifact")
        if artifact:
            path = artifact.get("path", "")
            jar_path = os.path.join(LIBRARIES_DIR, path)
            if os.path.exists(jar_path):
                cp.append(jar_path)
    client_jar = os.path.join(VERSIONS_DIR, version_id, f"{version_id}.jar")
    if os.path.exists(client_jar):
        cp.append(client_jar)
    return os.pathsep.join(cp)

def download_client(version_json, version_id, logger=None):
    downloads = version_json.get("downloads", {})
    client_info = downloads.get("client", {})
    url = client_info.get("url", "")
    sha1 = client_info.get("sha1", "")
    if not url:
        return False
    dest = os.path.join(VERSIONS_DIR, version_id, f"{version_id}.jar")
    if os.path.exists(dest):
        if sha1 and sha1_file(dest) == sha1:
            return True
    if logger:
        logger.log(f"Descargando client.jar...")
    return download_file(url, dest, timeout=120)

# ============================================================
# SKINS
# ============================================================
def download_skin(username, dest_dir, logger=None):
    ensure_dir(dest_dir)
    try:
        url = f"https://api.mojang.com/users/profiles/minecraft/{urllib.parse.quote(username)}"
        req = urllib.request.Request(url, headers={"User-Agent": "MCLauncher/1.0"})
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
        uuid = data.get("id", "")
        if not uuid:
            if logger:
                logger.log(f"Jugador {username} no encontrado")
            return None
    except Exception as e:
        if logger:
            logger.log(f"Error buscando jugador {username}: {e}")
        return None
    try:
        url = f"https://sessionserver.mojang.com/session/minecraft/profile/{uuid}"
        req = urllib.request.Request(url, headers={"User-Agent": "MCLauncher/1.0"})
        with urllib.request.urlopen(req, timeout=15) as response:
            data = json.loads(response.read().decode("utf-8"))
        properties = data.get("properties", [])
        skin_url = None
        for prop in properties:
            if prop.get("name") == "textures":
                import base64
                textures = json.loads(base64.b64decode(prop.get("value", "")).decode("utf-8"))
                skin_url = textures.get("textures", {}).get("SKIN", {}).get("url", "")
                break
        if not skin_url:
            if logger:
                logger.log(f"No se encontro skin para {username}")
            return None
    except Exception as e:
        if logger:
            logger.log(f"Error obteniendo skin: {e}")
        return None
    dest = os.path.join(dest_dir, f"{username}.png")
    if download_file(skin_url, dest, timeout=30):
        if logger:
            logger.log(f"Skin de {username} descargada")
        return dest
    return None

def inject_skin_to_jar(skin_path, version_id, logger=None):
    client_jar = os.path.join(VERSIONS_DIR, version_id, f"{version_id}.jar")
    if not os.path.exists(client_jar):
        if logger:
            logger.log("ERROR: client.jar no encontrado")
        return False
    backup = client_jar + ".backup"
    if not os.path.exists(backup):
        shutil.copy2(client_jar, backup)
    try:
        temp_dir = os.path.join(LAUNCHER_DIR, "temp_skin")
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
        ensure_dir(temp_dir)
        with zipfile.ZipFile(client_jar, "r") as z:
            z.extractall(temp_dir)
        assets_dir = os.path.join(temp_dir, "assets", "minecraft", "textures", "entity")
        ensure_dir(assets_dir)
        for target in ["steve.png", "alex.png"]:
            dest = os.path.join(assets_dir, target)
            shutil.copy2(skin_path, dest)
        with zipfile.ZipFile(client_jar, "w", zipfile.ZIP_DEFLATED) as zout:
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, temp_dir)
                    zout.write(file_path, arcname)
        shutil.rmtree(temp_dir)
        if logger:
            logger.log(f"Skin inyectada en {version_id}")
        return True
    except Exception as e:
        if logger:
            logger.log(f"ERROR inyectando skin: {e}")
        if os.path.exists(backup):
            shutil.copy2(backup, client_jar)
        return False

# ============================================================
# CLASE PRINCIPAL DEL LAUNCHER
# ============================================================
class MinecraftLauncherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Minecraft Launcher v4.3 - Sin CMD")
        self.root.geometry("950x800")
        self.root.configure(bg="#0f0f1a")
        self.root.resizable(True, True)

        self.versions = []
        self.version_manifest = None
        self.skin_path = None
        self.skin_preview_image = None

        self.active_sessions = {}
        self.session_counter = 0

        self.setup_styles()
        self.setup_ui()
        self.load_versions()
        self.check_java()
        self.refresh_sessions_list()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#0f0f1a")
        style.configure("Card.TFrame", background="#1a1a2e")
        style.configure("TLabel", background="#1a1a2e", foreground="#e0e0ff", font=("Segoe UI", 10))
        style.configure("Header.TLabel", background="#0f0f1a", foreground="#7ee8fa", font=("Segoe UI", 16, "bold"))
        style.configure("Subheader.TLabel", background="#1a1a2e", foreground="#7ee8fa", font=("Segoe UI", 11, "bold"))
        style.configure("TButton", background="#3a3a5c", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        style.map("TButton", background=[("active", "#4a4a7c")])
        style.configure("Accent.TButton", background="#7ee8fa", foreground="#0f0f1a", font=("Segoe UI", 12, "bold"))
        style.map("Accent.TButton", background=[("active", "#5ec8da")])
        style.configure("Danger.TButton", background="#ff6b6b", foreground="#ffffff", font=("Segoe UI", 9, "bold"))
        style.map("Danger.TButton", background=[("active", "#ff4444")])
        style.configure("Info.TButton", background="#4ecdc4", foreground="#0f0f1a", font=("Segoe UI", 9, "bold"))
        style.map("Info.TButton", background=[("active", "#3dbbb3")])
        style.configure("TCombobox", fieldbackground="#1e1e3a", background="#1e1e3a", foreground="#e0e0ff")
        style.configure("TEntry", fieldbackground="#1e1e3a", foreground="#e0e0ff")
        style.configure("TCheckbutton", background="#1a1a2e", foreground="#e0e0ff")
        style.configure("Horizontal.TProgressbar", background="#7ee8fa", troughcolor="#1a1a2e")

    def setup_ui(self):
        self.canvas = tk.Canvas(self.root, bg="#0f0f1a", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.main_frame = ttk.Frame(self.canvas, style="TFrame")

        self.main_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.main_frame, anchor="nw", width=930)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        header_frame = ttk.Frame(self.main_frame, style="TFrame")
        header_frame.pack(fill="x", padx=20, pady=(20, 10))
        ttk.Label(header_frame, text="MINECRAFT LAUNCHER", style="Header.TLabel").pack(side="left")
        self.java_label = ttk.Label(header_frame, text="Java: buscando...", foreground="#ff6b6b", font=("Segoe UI", 9))
        self.java_label.pack(side="right")

        sessions_card = tk.Frame(self.main_frame, bg="#1a1a2e", highlightbackground="#2a2a4e", highlightthickness=1)
        sessions_card.pack(fill="x", padx=20, pady=10)
        ttk.Label(sessions_card, text="SESIONES ACTIVAS", style="Subheader.TLabel").pack(anchor="w", padx=15, pady=(15, 10))
        self.sessions_list_frame = tk.Frame(sessions_card, bg="#1a1a2e")
        self.sessions_list_frame.pack(fill="x", padx=15, pady=(0, 15))
        self.no_sessions_label = tk.Label(self.sessions_list_frame, text="No hay sesiones activas",
                                          bg="#1a1a2e", fg="#8888aa", font=("Segoe UI", 10))
        self.no_sessions_label.pack(anchor="w")

        config_card = tk.Frame(self.main_frame, bg="#1a1a2e", highlightbackground="#2a2a4e", highlightthickness=1)
        config_card.pack(fill="x", padx=20, pady=10)
        ttk.Label(config_card, text="CONFIGURACION DE SESION", style="Subheader.TLabel").pack(anchor="w", padx=15, pady=(15, 10))

        user_frame = tk.Frame(config_card, bg="#1a1a2e")
        user_frame.pack(fill="x", padx=15, pady=5)
        tk.Label(user_frame, text="USUARIO", bg="#1a1a2e", fg="#8888aa", font=("Segoe UI", 9)).pack(anchor="w")
        self.username_var = tk.StringVar(value="Player")
        self.username_entry = tk.Entry(user_frame, textvariable=self.username_var, bg="#1e1e3a", fg="#e0e0ff",
                                       insertbackground="#e0e0ff", font=("Segoe UI", 11), relief="flat",
                                       highlightbackground="#3a3a5c", highlightthickness=1)
        self.username_entry.pack(fill="x", pady=(3, 0), ipady=5)

        ver_frame = tk.Frame(config_card, bg="#1a1a2e")
        ver_frame.pack(fill="x", padx=15, pady=5)
        tk.Label(ver_frame, text="VERSION", bg="#1a1a2e", fg="#8888aa", font=("Segoe UI", 9)).pack(anchor="w")
        self.version_var = tk.StringVar()
        self.version_combo = ttk.Combobox(ver_frame, textvariable=self.version_var, state="readonly", font=("Segoe UI", 11))
        self.version_combo.pack(fill="x", pady=(3, 0))

        custom_frame = tk.Frame(config_card, bg="#1a1a2e")
        custom_frame.pack(fill="x", padx=15, pady=5)
        self.custom_var = tk.BooleanVar(value=False)
        tk.Checkbutton(custom_frame, text="Usar version personalizada", variable=self.custom_var,
                       bg="#1a1a2e", fg="#e0e0ff", selectcolor="#1e1e3a", activebackground="#1a1a2e",
                       activeforeground="#7ee8fa", font=("Segoe UI", 10)).pack(side="left")
        self.custom_version_var = tk.StringVar(value="1.21")
        self.custom_entry = tk.Entry(custom_frame, textvariable=self.custom_version_var, bg="#1e1e3a", fg="#e0e0ff",
                                      insertbackground="#e0e0ff", font=("Segoe UI", 10), relief="flat",
                                      highlightbackground="#3a3a5c", highlightthickness=1, width=15)
        self.custom_entry.pack(side="left", padx=(10, 0), ipady=3)

        loader_frame = tk.Frame(config_card, bg="#1a1a2e")
        loader_frame.pack(fill="x", padx=15, pady=5)
        tk.Label(loader_frame, text="MODLOADER", bg="#1a1a2e", fg="#8888aa", font=("Segoe UI", 9)).pack(anchor="w")
        self.loader_var = tk.StringVar(value="Vanilla")
        self.loader_combo = ttk.Combobox(loader_frame, textvariable=self.loader_var,
                                         values=["Vanilla", "Forge", "Fabric"], state="readonly", font=("Segoe UI", 11))
        self.loader_combo.pack(fill="x", pady=(3, 0))

        modpack_card = tk.Frame(self.main_frame, bg="#1a1a2e", highlightbackground="#2a2a4e", highlightthickness=1)
        modpack_card.pack(fill="x", padx=20, pady=10)
        ttk.Label(modpack_card, text="MOD PACKS PREDEFINIDOS", style="Subheader.TLabel").pack(anchor="w", padx=15, pady=(15, 10))
        mp_frame = tk.Frame(modpack_card, bg="#1a1a2e")
        mp_frame.pack(fill="x", padx=15, pady=5)
        tk.Label(mp_frame, text="PACK", bg="#1a1a2e", fg="#8888aa", font=("Segoe UI", 9)).pack(anchor="w")
        self.modpack_var = tk.StringVar(value="Ninguno")
        self.modpack_combo = ttk.Combobox(mp_frame, textvariable=self.modpack_var,
                                          values=list(MOD_PACKS.keys()), state="readonly", font=("Segoe UI", 11))
        self.modpack_combo.pack(fill="x", pady=(3, 0))
        self.modpack_combo.bind("<<ComboboxSelected>>", self.on_modpack_change)
        self.modpack_desc = tk.Label(modpack_card, text=MOD_PACKS["Ninguno"]["description"],
                                     bg="#1a1a2e", fg="#8888aa", font=("Segoe UI", 9), wraplength=800, justify="left")
        self.modpack_desc.pack(anchor="w", padx=15, pady=(5, 10))
        btn_frame = tk.Frame(modpack_card, bg="#1a1a2e")
        btn_frame.pack(fill="x", padx=15, pady=(0, 15))
        tk.Button(btn_frame, text="Abrir carpeta de mods", command=self.on_open_mods,
                  bg="#3a3a5c", fg="#ffffff", font=("Segoe UI", 9), relief="flat",
                  activebackground="#4a4a7c", cursor="hand2").pack(side="left")
        self.modpack_status = tk.Label(btn_frame, text="", bg="#1a1a2e", fg="#7ee8fa", font=("Segoe UI", 9))
        self.modpack_status.pack(side="left", padx=(15, 0))

        skin_card = tk.Frame(self.main_frame, bg="#1a1a2e", highlightbackground="#2a2a4e", highlightthickness=1)
        skin_card.pack(fill="x", padx=20, pady=10)
        ttk.Label(skin_card, text="SKIN PERSONALIZADA", style="Subheader.TLabel").pack(anchor="w", padx=15, pady=(15, 10))
        skin_input = tk.Frame(skin_card, bg="#1a1a2e")
        skin_input.pack(fill="x", padx=15, pady=5)
        tk.Label(skin_input, text="Jugador premium:", bg="#1a1a2e", fg="#8888aa", font=("Segoe UI", 10)).pack(side="left")
        self.skin_name_var = tk.StringVar(value="Notch")
        tk.Entry(skin_input, textvariable=self.skin_name_var, bg="#1e1e3a", fg="#e0e0ff",
                 insertbackground="#e0e0ff", font=("Segoe UI", 10), relief="flat",
                 highlightbackground="#3a3a5c", highlightthickness=1, width=20).pack(side="left", padx=(5, 5), ipady=3)
        tk.Button(skin_input, text="Descargar", command=self.on_download_skin,
                  bg="#3a3a5c", fg="#ffffff", font=("Segoe UI", 9), relief="flat",
                  activebackground="#4a4a7c", cursor="hand2").pack(side="left", padx=2)
        tk.Button(skin_input, text="Importar", command=self.on_import_skin,
                  bg="#3a3a5c", fg="#ffffff", font=("Segoe UI", 9), relief="flat",
                  activebackground="#4a4a7c", cursor="hand2").pack(side="left", padx=2)
        tk.Button(skin_input, text="Aplicar", command=self.on_inject_skin,
                  bg="#5a3a5c", fg="#ffffff", font=("Segoe UI", 9), relief="flat",
                  activebackground="#7a4a7c", cursor="hand2").pack(side="left", padx=2)
        self.skin_preview_label = tk.Label(skin_card, text="Sin skin", bg="#1a1a2e", fg="#8888aa",
                                           font=("Segoe UI", 9), width=20, height=5)
        self.skin_preview_label.pack(anchor="w", padx=15, pady=(5, 10))
        self.skin_status = tk.Label(skin_card, text="", bg="#1a1a2e", fg="#7ee8fa", font=("Segoe UI", 9))
        self.skin_status.pack(anchor="w", padx=15, pady=(0, 10))

        progress_card = tk.Frame(self.main_frame, bg="#1a1a2e", highlightbackground="#2a2a4e", highlightthickness=1)
        progress_card.pack(fill="x", padx=20, pady=10)
        self.progress = ttk.Progressbar(progress_card, mode="determinate", length=400)
        self.progress.pack(fill="x", padx=15, pady=15)

        play_frame = tk.Frame(self.main_frame, bg="#0f0f1a")
        play_frame.pack(fill="x", padx=20, pady=10)
        self.play_btn = tk.Button(play_frame, text="NUEVA SESION", command=self.on_play,
                                  bg="#7ee8fa", fg="#0f0f1a", font=("Segoe UI", 16, "bold"),
                                  relief="flat", padx=40, pady=12, cursor="hand2")
        self.play_btn.pack(fill="x")
        self.play_btn.bind("<Enter>", lambda e: self.play_btn.config(bg="#5ec8da"))
        self.play_btn.bind("<Leave>", lambda e: self.play_btn.config(bg="#7ee8fa"))

        console_card = tk.Frame(self.main_frame, bg="#0a0a14", highlightbackground="#2a2a4e", highlightthickness=1)
        console_card.pack(fill="both", expand=True, padx=20, pady=10)
        tk.Label(console_card, text="CONSOLA", bg="#0a0a14", fg="#7ee8fa",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=10, pady=(10, 5))
        self.console = scrolledtext.ScrolledText(console_card, bg="#0a0a14", fg="#a0a0cc",
                                                  insertbackground="#e0e0ff", font=("Consolas", 9),
                                                  relief="flat", height=12, state="normal")
        self.console.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.logger = Logger(self.console)

    def refresh_sessions_list(self):
        for widget in self.sessions_list_frame.winfo_children():
            widget.destroy()

        dead = []
        for sid, session in self.active_sessions.items():
            proc = session.get("proc")
            if proc and proc.poll() is not None:
                dead.append(sid)
        for sid in dead:
            del self.active_sessions[sid]

        if not self.active_sessions:
            self.no_sessions_label = tk.Label(self.sessions_list_frame, text="No hay sesiones activas",
                                              bg="#1a1a2e", fg="#8888aa", font=("Segoe UI", 10))
            self.no_sessions_label.pack(anchor="w")
            self.root.after(3000, self.refresh_sessions_list)
            return

        for sid, session in self.active_sessions.items():
            row = tk.Frame(self.sessions_list_frame, bg="#252540")
            row.pack(fill="x", pady=2)

            elapsed = time.time() - session.get("start_time", time.time())
            mins = int(elapsed // 60)
            secs = int(elapsed % 60)
            status = "CORRIENDO" if session.get("proc") and session["proc"].poll() is None else "CERRADA"
            color = "#7ee8fa" if status == "CORRIENDO" else "#8888aa"

            info = f"#{sid} | {session['name']} | {session['version']} | {mins}m {secs}s | "
            tk.Label(row, text=info, bg="#252540", fg="#e0e0ff", font=("Segoe UI", 10)).pack(side="left", padx=10)
            tk.Label(row, text=status, bg="#252540", fg=color, font=("Segoe UI", 10, "bold")).pack(side="left")

            tk.Button(row, text="Ver log", command=lambda s=sid: self.view_session_log(s),
                      bg="#4ecdc4", fg="#0f0f1a", font=("Segoe UI", 9), relief="flat",
                      activebackground="#3dbbb3", cursor="hand2").pack(side="right", padx=5, pady=3)
            tk.Button(row, text="Cerrar", command=lambda s=sid: self.close_session(s),
                      bg="#ff6b6b", fg="#ffffff", font=("Segoe UI", 9), relief="flat",
                      activebackground="#ff4444", cursor="hand2").pack(side="right", padx=5, pady=3)

        self.root.after(3000, self.refresh_sessions_list)

    def view_session_log(self, session_id):
        session = self.active_sessions.get(session_id)
        if not session:
            return
        log_path = session.get("log_path", "")
        if os.path.exists(log_path):
            try:
                with open(log_path, "r", encoding="utf-8") as f:
                    content = f.read()
                win = tk.Toplevel(self.root)
                win.title(f"Log Sesion #{session_id}")
                win.geometry("700x500")
                win.configure(bg="#0a0a14")
                txt = scrolledtext.ScrolledText(win, bg="#0a0a14", fg="#a0a0cc",
                                                font=("Consolas", 9), relief="flat")
                txt.pack(fill="both", expand=True, padx=10, pady=10)
                txt.insert(tk.END, content)
                txt.see(tk.END)
                txt.config(state="disabled")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo leer el log: {e}")
        else:
            messagebox.showinfo("Sin log", "El archivo de log no existe aun")

    def close_session(self, session_id):
        session = self.active_sessions.get(session_id)
        if not session:
            return
        proc = session.get("proc")
        if proc and proc.poll() is None:
            try:
                proc.terminate()
                self.logger.log(f"Sesion #{session_id} cerrada")
            except:
                pass
        if session_id in self.active_sessions:
            del self.active_sessions[session_id]
        self.refresh_sessions_list()

    def check_java(self):
        java = find_java()
        if java:
            try:
                result = subprocess.run([java, "-version"], capture_output=True, text=True, timeout=10)
                ver_line = result.stderr.splitlines()[0] if result.stderr else ""
                self.java_label.config(text=f"Java: {ver_line}", foreground="#7ee8fa")
                self.logger.log(f"Java detectado: {java}")
            except:
                self.java_label.config(text="Java: detectado", foreground="#7ee8fa")
        else:
            self.java_label.config(text="Java: NO ENCONTRADO - Instala Java 17+", foreground="#ff6b6b")
            self.logger.log("ADVERTENCIA: Java no encontrado. Instala Java 17+ desde adoptium.net")

    def load_versions(self):
        self.logger.log("Cargando lista de versiones...")
        self.version_manifest = get_version_manifest()
        if not self.version_manifest:
            self.logger.log("ERROR: No se pudo cargar lista de versiones")
            return
        self.versions = [v["id"] for v in self.version_manifest.get("versions", [])]
        release = self.version_manifest.get("latest", {}).get("release", "")
        snapshot = self.version_manifest.get("latest", {}).get("snapshot", "")
        display = []
        for v in self.versions:
            if v == release:
                display.append(f"{v} [Release]")
            elif v == snapshot:
                display.append(f"{v} [Snapshot]")
            else:
                display.append(v)
        self.version_combo["values"] = display
        if release:
            self.version_var.set(f"{release} [Release]")
        self.logger.log(f"Versiones cargadas: {len(self.versions)} disponibles")

    def on_modpack_change(self, event=None):
        pack_name = self.modpack_var.get()
        pack = MOD_PACKS.get(pack_name, {})
        self.modpack_desc.config(text=pack.get("description", ""))
        loader = pack.get("loader", "Vanilla")
        version = pack.get("version")
        if loader in ["Forge", "Fabric"]:
            self.loader_var.set(loader)
        if version:
            for v in self.version_combo["values"]:
                if version in v:
                    self.version_var.set(v)
                    break
            if version not in self.version_var.get():
                self.custom_var.set(True)
                self.custom_version_var.set(version)

    def on_open_mods(self):
        mods_dir = os.path.join(MINECRAFT_DIR, "mods")
        ensure_dir(mods_dir)
        os.startfile(mods_dir)

    def on_download_skin(self):
        username = self.skin_name_var.get().strip()
        if not username:
            return
        self.logger.log(f"Descargando skin de {username}...")
        self.skin_path = download_skin(username, SKINS_DIR, self.logger)
        if self.skin_path:
            self.skin_status.config(text=f"Skin: {os.path.basename(self.skin_path)}")
            self.update_skin_preview(self.skin_path)
        else:
            self.skin_status.config(text="ERROR: No se pudo descargar la skin", fg="#ff6b6b")

    def on_import_skin(self):
        path = filedialog.askopenfilename(filetypes=[("PNG files", "*.png")])
        if path:
            ensure_dir(SKINS_DIR)
            dest = os.path.join(SKINS_DIR, f"imported_{os.path.basename(path)}")
            shutil.copy2(path, dest)
            self.skin_path = dest
            self.skin_status.config(text=f"Skin importada: {os.path.basename(dest)}")
            self.update_skin_preview(dest)
            self.logger.log(f"Skin importada: {dest}")

    def update_skin_preview(self, path):
        if not HAS_PILLOW:
            self.skin_preview_label.config(text="Preview no disponible (instala Pillow)")
            return
        try:
            img = Image.open(path)
            img = img.resize((80, 80), Image.LANCZOS)
            self.skin_preview_image = ImageTk.PhotoImage(img)
            self.skin_preview_label.config(image=self.skin_preview_image, text="", width=80, height=80)
        except Exception as e:
            self.skin_preview_label.config(text=f"Error preview: {e}")

    def on_inject_skin(self):
        if not self.skin_path or not os.path.exists(self.skin_path):
            messagebox.showwarning("Sin skin", "Descarga o importa una skin primero")
            return
        version = self.get_selected_version()
        if not version:
            messagebox.showwarning("Sin version", "Selecciona una version primero")
            return
        self.logger.log(f"Inyectando skin en {version}...")
        if inject_skin_to_jar(self.skin_path, version, self.logger):
            self.skin_status.config(text=f"Skin aplicada en {version}", fg="#7ee8fa")
        else:
            self.skin_status.config(text="ERROR aplicando skin", fg="#ff6b6b")

    def get_selected_version(self):
        if self.custom_var.get():
            return self.custom_version_var.get().strip()
        ver = self.version_var.get()
        return ver.replace(" [Release]", "").replace(" [Snapshot]", "")

    def on_play(self):
        version = self.get_selected_version()
        username = self.username_var.get().strip() or "Player"
        loader = self.loader_var.get()
        pack_name = self.modpack_var.get()

        if not version:
            messagebox.showwarning("Sin version", "Selecciona una version de Minecraft")
            return

        self.play_btn.config(state="disabled", text="Preparando...")
        self.progress["value"] = 0

        thread = threading.Thread(target=self.launch_game, args=(version, username, loader, pack_name))
        thread.daemon = True
        thread.start()

    def _read_session_output(self, proc, session_id, log_path):
        """Lee la salida de una sesion en tiempo real y la guarda en archivo."""
        try:
            with open(log_path, "a", encoding="utf-8") as log_file:
                for line in proc.stdout:
                    try:
                        line_str = line.decode("utf-8", errors="replace").rstrip()
                    except:
                        line_str = str(line).rstrip()
                    if line_str:
                        log_file.write(line_str + "\n")
                        log_file.flush()
                        self.logger.log(f"[#{session_id}] {line_str}")
        except Exception as e:
            self.logger.log(f"[#{session_id}] ERROR leyendo salida: {e}")

    def launch_game(self, version_id, username, loader, pack_name):
        try:
            self.session_counter += 1
            session_id = self.session_counter
            session_name = f"{username}"

            session_game_dir = os.path.join(SESSIONS_DIR, f"session_{session_id}")
            ensure_dir(session_game_dir)
            session_mods_dir = os.path.join(session_game_dir, "mods")
            ensure_dir(session_mods_dir)
            session_log = os.path.join(session_game_dir, "session.log")

            self.logger.log(f"=== SESION #{session_id} ===")
            self.logger.log(f"Usuario: {username}")
            self.logger.log(f"Version: {version_id}")
            self.logger.log(f"Modloader: {loader}")
            self.logger.log(f"Mod Pack: {pack_name}")
            self.logger.log(f"Directorio: {session_game_dir}")

            # 1. Obtener version JSON
            self.root.after(0, lambda: self.play_btn.config(text="Descargando version..."))
            version_json = get_version_json(version_id)
            if not version_json:
                self.logger.log("ERROR: No se pudo obtener la version. Verifica tu conexion.")
                self.root.after(0, lambda: self.play_btn.config(state="normal", text="NUEVA SESION"))
                return
            self.progress["value"] = 10

            # 2. Descargar client.jar
            self.root.after(0, lambda: self.play_btn.config(text="Descargando cliente..."))
            if not download_client(version_json, version_id, self.logger):
                self.logger.log("ERROR: No se pudo descargar client.jar")
                self.root.after(0, lambda: self.play_btn.config(state="normal", text="NUEVA SESION"))
                return
            self.progress["value"] = 25

            # 3. Descargar librerias
            self.root.after(0, lambda: self.play_btn.config(text="Descargando librerias..."))
            download_libraries(version_json, self.logger)
            self.progress["value"] = 50

            # 4. Descargar assets
            self.root.after(0, lambda: self.play_btn.config(text="Descargando assets..."))
            download_assets(version_json, self.logger)
            self.progress["value"] = 65

            # 5. Extraer nativas
            natives_dir = extract_natives(version_json, version_id, self.logger)

            # 6. Instalar modloader
            actual_version = version_id
            if loader == "Forge":
                self.root.after(0, lambda: self.play_btn.config(text="Instalando Forge..."))
                if not install_forge(version_id, self.logger):
                    self.logger.log("ERROR: No se pudo instalar Forge")
                    self.root.after(0, lambda: self.play_btn.config(state="normal", text="NUEVA SESION"))
                    return
                forge_ver = f"{version_id}-47.2.0" if version_id == "1.20.1" else f"{version_id}-latest"
                actual_version = f"forge-{forge_ver}"
                forge_json = get_version_json(actual_version)
                if forge_json:
                    version_json = forge_json
                    download_libraries(version_json, self.logger)

            elif loader == "Fabric":
                self.root.after(0, lambda: self.play_btn.config(text="Instalando Fabric..."))
                if not install_fabric(version_id, self.logger):
                    self.logger.log("ERROR: No se pudo instalar Fabric")
                    self.root.after(0, lambda: self.play_btn.config(state="normal", text="NUEVA SESION"))
                    return
                fabric_ver = f"fabric-loader-0.15.7-{version_id}"
                actual_version = fabric_ver
                fabric_json = get_version_json(actual_version)
                if fabric_json:
                    version_json = fabric_json
                    download_libraries(version_json, self.logger)

            self.progress["value"] = 75

            # 7. Descargar mods del pack
            if pack_name != "Ninguno":
                self.root.after(0, lambda: self.play_btn.config(text="Descargando mods..."))
                pack = MOD_PACKS.get(pack_name, {})
                pack_loader = pack.get("loader", "Vanilla")
                pack_version = pack.get("version", version_id)
                mods = pack.get("mods", [])

                total_mods = len(mods)
                for i, mod in enumerate(mods):
                    self.logger.log(f"[{i+1}/{total_mods}] {mod['name']}...")
                    download_mod_from_modrinth(mod["id"], pack_version, pack_loader, session_mods_dir, self.logger)
                    progress = 75 + (20 * (i + 1) // total_mods)
                    self.root.after(0, lambda p=progress: self.progress.config(value=p))

                self.logger.log(f"Pack {pack_name} listo")

            self.progress["value"] = 95

            # 8. Classpath
            classpath = build_classpath(version_json, actual_version)

            # 9. Java
            java = find_java()
            if not java:
                self.logger.log("ERROR: Java no encontrado. Instala Java 17+ desde adoptium.net")
                self.root.after(0, lambda: self.play_btn.config(state="normal", text="NUEVA SESION"))
                return

            try:
                java_ver_result = subprocess.run([java, "-version"], capture_output=True, text=True, timeout=10)
                java_ver_str = java_ver_result.stderr
                self.logger.log(f"Java detectado: {java_ver_str.splitlines()[0] if java_ver_str else 'desconocido'}")
            except:
                pass

            # Argumentos JVM
            jvm_args = [
                java,
                "-Xms1G",
                "-Xmx4G",
                "-XX:+UseG1GC",
                "-XX:+ParallelRefProcEnabled",
                "-XX:MaxGCPauseMillis=200",
                "-XX:+UnlockExperimentalVMOptions",
                "-XX:+DisableExplicitGC",
                "-XX:G1NewSizePercent=30",
                "-XX:G1MaxNewSizePercent=40",
                "-XX:G1HeapRegionSize=8M",
                "-XX:G1ReservePercent=20",
                "-Djava.library.path=" + natives_dir,
                "-Dminecraft.launcher.brand=MCLauncher",
                "-Dminecraft.launcher.version=4.3",
                "-cp", classpath,
            ]

            # Modulos para Java 9+
            try:
                java_major = 0
                ver_output = subprocess.run([java, "-version"], capture_output=True, text=True, timeout=5).stderr
                if '"' in ver_output:
                    ver_num = ver_output.split('"')[1]
                    if ver_num.startswith("1."):
                        java_major = int(ver_num.split(".")[1])
                    else:
                        java_major = int(ver_num.split(".")[0])
            except:
                java_major = 17

            if java_major >= 9:
                jvm_args.extend([
                    "--add-opens=java.base/java.util.jar=ALL-UNNAMED",
                    "--add-opens=java.base/java.lang.reflect=ALL-UNNAMED",
                    "--add-opens=java.base/java.text=ALL-UNNAMED",
                    "--add-opens=java.desktop/java.awt.font=ALL-UNNAMED",
                    "--add-opens=java.desktop/java.awt.image=ALL-UNNAMED",
                ])

            main_class = version_json.get("mainClass", "net.minecraft.client.main.Main")

            # 10. Argumentos del juego
            uuid_val = get_offline_uuid(username)
            asset_index = version_json.get("assetIndex", {}).get("id", version_id)

            is_legacy = version_id.startswith("1.8") or version_id.startswith("1.7") or version_id.startswith("1.12")

            if is_legacy:
                game_args = [
                    main_class,
                    "--username", username,
                    "--version", actual_version,
                    "--gameDir", session_game_dir,
                    "--assetsDir", ASSETS_DIR,
                    "--assetIndex", asset_index,
                    "--uuid", uuid_val,
                    "--accessToken", "0",
                    "--userType", "legacy",
                    "--versionType", "release",
                ]
            else:
                game_args = [
                    main_class,
                    "--username", username,
                    "--version", actual_version,
                    "--gameDir", session_game_dir,
                    "--assetsDir", ASSETS_DIR,
                    "--assetIndex", asset_index,
                    "--uuid", uuid_val,
                    "--accessToken", "0",
                    "--userType", "msa",
                    "--versionType", "release",
                ]

            cmd = jvm_args + game_args

            # Guardar comando para debug
            debug_cmd = " ".join(f'"{arg}"' if " " in arg else arg for arg in cmd)
            debug_path = os.path.join(session_game_dir, "run_debug.bat")
            with open(debug_path, "w", encoding="utf-8") as f:
                f.write("@echo off\n")
                f.write(f"cd /d \"{session_game_dir}\"\n")
                f.write(f"{debug_cmd}\n")
                f.write("pause\n")

            self.logger.log(f"Comando completo guardado en: {debug_path}")
            self.logger.log(f"Main class: {main_class}")
            self.logger.log(f"Classpath length: {len(classpath)} chars")

            self.progress["value"] = 100
            self.root.after(0, lambda: self.play_btn.config(text="Lanzando..."))

            # 11. Ejecutar SIN VENTANA DE CMD
            # CREATE_NO_WINDOW oculta la consola negra de Windows
            # pero stdout=PIPE sigue funcionando para leer el log
            self.logger.log(f"Lanzando Minecraft sesion #{session_id} (sin ventana CMD)...")

            try:
                # Solo en Windows usamos CREATE_NO_WINDOW
                if sys.platform == "win32":
                    proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        cwd=session_game_dir,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                    )
                else:
                    proc = subprocess.Popen(
                        cmd,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT,
                        cwd=session_game_dir,
                    )
            except Exception as e:
                self.logger.log(f"ERROR al lanzar proceso: {e}")
                self.logger.log(f"Comando: {debug_cmd[:500]}...")
                self.root.after(0, lambda: self.play_btn.config(state="normal", text="NUEVA SESION"))
                return

            # Thread para leer salida en tiempo real
            reader_thread = threading.Thread(
                target=self._read_session_output,
                args=(proc, session_id, session_log),
                daemon=True
            )
            reader_thread.start()

            # Registrar sesion
            self.active_sessions[session_id] = {
                "proc": proc,
                "name": username,
                "version": version_id,
                "start_time": time.time(),
                "game_dir": session_game_dir,
                "log_path": session_log,
                "thread": reader_thread,
            }

            self.logger.log(f"Sesion #{session_id} iniciada. PID: {proc.pid}")
            self.logger.log(f"Minecraft se abrio sin ventana de CMD.")
            self.logger.log(f"Si la ventana del juego no aparece en 30 segundos, revisa el log con 'Ver log'")

            self.root.after(0, self.refresh_sessions_list)

        except Exception as e:
            self.logger.log(f"ERROR CRITICO: {e}")
            import traceback
            self.logger.log(traceback.format_exc())
        finally:
            self.root.after(0, lambda: self.play_btn.config(state="normal", text="NUEVA SESION"))
            self.root.after(0, lambda: self.progress.config(value=0))

# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = MinecraftLauncherApp(root)
    root.mainloop()
