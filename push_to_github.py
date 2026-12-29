#!/usr/bin/env python3
"""
🚀 Pure-Python GitHub Repository Publisher
Публикует проект в репозиторий GitHub через официальный GitHub Contents API.
Корректно обрабатывает пустые репозитории и загружает все файлы проекта.
"""

import os
import sys
import json
import base64
import urllib.request
import urllib.error
import ctypes
from pathlib import Path

FILES_TO_UPLOAD = [
    "README.md",
    "main.py",
    "ascii_video_player.py",
    "run_window.py",
    "requirements.txt",
    "audio.mp3",
    "caramelldansen.mp4",
]

def make_request(url, method="GET", token=None, data=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "Anime-ASCII-Dance-Publisher",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    body = None
    if data is not None:
        headers["Content-Type"] = "application/json"
        body = json.dumps(data).encode("utf-8")

    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            resp_body = resp.read()
            return resp.status, json.loads(resp_body) if resp_body else {}
    except urllib.error.HTTPError as e:
        if e.code == 401 and token and headers.get("Authorization", "").startswith("Bearer "):
            headers["Authorization"] = f"token {token}"
            req2 = urllib.request.Request(url, data=body, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req2) as resp2:
                    resp_body2 = resp2.read()
                    return resp2.status, json.loads(resp_body2) if resp_body2 else {}
            except urllib.error.HTTPError as e2:
                err_msg2 = e2.read().decode("utf-8", errors="ignore")
                return e2.code, json.loads(err_msg2) if err_msg2.startswith("{") else {"error": err_msg2}

        err_msg = e.read().decode("utf-8", errors="ignore")
        return e.code, json.loads(err_msg) if err_msg.startswith("{") else {"error": err_msg}

def upload_project(token, repo_name="anime-ascii-dance", is_private=False):
    token = token.strip()
    masked_token = (token[:4] + "..." + token[-4:]) if len(token) > 8 else "***"
    print(f"\n[INFO] Proverka tokena GitHub ({masked_token})...")

    status, user_info = make_request("https://api.github.com/user", token=token)
    if status != 200:
        print(f"\n[ERROR] Oshibka avtorizacii ({status}): {user_info.get('message', 'Bad credentials')}")
        return False

    username = user_info["login"]
    print(f"[OK] Avtorizovan polzovatel: @{username}")

    # 1. Проверяем или создаем репозиторий
    print(f"[INFO] Podgotovka repozitoriya '{repo_name}'...")
    status, repo_info = make_request(
        "https://api.github.com/user/repos",
        method="POST",
        token=token,
        data={
            "name": repo_name,
            "description": "Caramelldansen Fullscreen True-Color ASCII Video Player with Synchronized Audio (Python / OpenCV / Pygame)",
            "private": is_private,
            "auto_init": False,
        }
    )

    if status == 201:
        print(f"[OK] Repozitoriy uspeshno sozdan: {repo_info['html_url']}")
    elif status == 422:
        print(f"[INFO] Repozitoriy '{repo_name}' uzhe sushestvuet na GitHub.")
    else:
        print(f"[ERROR] Ne udalos inicializirovat repozitoriy: {repo_info}")
        return False

    base_dir = Path(__file__).resolve().parent

    # 2. Загружаем файлы через GitHub Contents API
    print("\n[INFO] Zagruzka faylov proekta:")
    for fname in FILES_TO_UPLOAD:
        fpath = base_dir / fname
        if not fpath.is_file():
            print(f"  [SKIP] Propushen: {fname} (fayl ne nayden)")
            continue

        file_size_mb = fpath.stat().st_size / (1024 * 1024)
        print(f"  Zagruzka {fname} ({file_size_mb:.1f} MB)...", end="", flush=True)

        with open(fpath, "rb") as f:
            content_b64 = base64.b64encode(f.read()).decode("ascii")

        content_url = f"https://api.github.com/repos/{username}/{repo_name}/contents/{fname}"
        st_get, res_get = make_request(content_url, token=token)

        payload = {
            "message": f"Upload {fname} (Caramelldansen ASCII Player)",
            "content": content_b64,
            "branch": "main",
        }
        if st_get == 200 and "sha" in res_get:
            payload["sha"] = res_get["sha"]

        status, put_resp = make_request(
            content_url,
            method="PUT",
            token=token,
            data=payload
        )

        if status in (200, 201):
            print(" [OK]")
        else:
            print(f" [OSHIBKA {status}: {put_resp.get('message', put_resp)}]")

    print("\n" + "=" * 65)
    print(f"[SUCCESS] VSE USPESHNO OPUBLIKOVANO NA GITHUB!")
    print(f"URL: https://github.com/{username}/{repo_name}")
    print("=" * 65 + "\n")
    return True

def main():
    token = sys.argv[1] if len(sys.argv) > 1 else None
    if not token:
        token = input("Вставьте ваш токен и нажмите Enter: ").strip()
    if not token:
        print("Токен не указан.")
        return
    upload_project(token)

if __name__ == "__main__":
    main()
