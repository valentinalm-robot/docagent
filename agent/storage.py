"""
agent/storage.py
Local JSON persistence for projects + on-disk storage for uploaded files.

Layout:
  data/projects.json              -> all project metadata
  data/uploads/<project_id>/...   -> uploaded files and product images

NOTE: On Streamlit Cloud the filesystem is ephemeral, so this resets on every
cold start. For local use it persists between runs.
"""

import os
import re
import json
import datetime
import threading

_BASE = os.path.join(os.path.dirname(__file__), "..", "data")
_PROJECTS_FILE = os.path.join(_BASE, "projects.json")
_UPLOADS_DIR = os.path.join(_BASE, "uploads")
_lock = threading.Lock()


def _ensure_dirs():
    os.makedirs(_BASE, exist_ok=True)
    os.makedirs(_UPLOADS_DIR, exist_ok=True)


def slugify(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip().lower()).strip("_")
    return s or "project"


def _read_all() -> dict:
    _ensure_dirs()
    if not os.path.exists(_PROJECTS_FILE):
        return {}
    try:
        with open(_PROJECTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def _write_all(data: dict):
    _ensure_dirs()
    tmp = _PROJECTS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, _PROJECTS_FILE)


def load_projects() -> dict:
    """Return {project_id: project_dict}."""
    with _lock:
        return _read_all()


def get_project(project_id: str) -> dict | None:
    return load_projects().get(project_id)


def save_project(project: dict):
    """Insert or update a single project. Sets updated_at automatically."""
    with _lock:
        data = _read_all()
        project["updated_at"] = datetime.datetime.now().isoformat(timespec="seconds")
        data[project["id"]] = project
        _write_all(data)


def delete_project(project_id: str):
    with _lock:
        data = _read_all()
        data.pop(project_id, None)
        _write_all(data)
    # remove uploaded files too
    pdir = os.path.join(_UPLOADS_DIR, project_id)
    if os.path.isdir(pdir):
        for root, _, files in os.walk(pdir, topdown=False):
            for fn in files:
                try:
                    os.remove(os.path.join(root, fn))
                except OSError:
                    pass
        try:
            os.rmdir(pdir)
        except OSError:
            pass


def new_project(product_name: str, robot_type: str = "Delivery") -> dict:
    """Build a fresh project skeleton (not yet saved)."""
    from templates.manual_template import DOCUMENT_CATEGORIES

    pid = slugify(product_name)
    documents = {}
    for cat in DOCUMENT_CATEGORIES:
        if cat.get("multiple"):
            documents[cat["id"]] = []
        else:
            documents[cat["id"]] = {
                "link": "",
                "description": "",
                "file_name": "",
                "file_path": "",
                "naming_ok": True,
            }
    return {
        "id": pid,
        "metadata": {
            "product_name": product_name.strip(),
            "model_version": "",
            "robot_type": robot_type,
            "doc_version": "v0.1",
            "issue_date": datetime.date.today().isoformat(),
        },
        "product_image": "",
        "description": "",
        "documents": documents,
        "manual_data": {},
        "stats": {},
        "history": [],
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }


def save_uploaded_file(project_id: str, category_id: str, filename: str, file_bytes: bytes) -> str:
    """Persist an uploaded file to disk. Returns the relative path stored in JSON."""
    _ensure_dirs()
    pdir = os.path.join(_UPLOADS_DIR, project_id)
    os.makedirs(pdir, exist_ok=True)
    safe_name = re.sub(r"[^a-zA-Z0-9._() -]+", "_", filename)
    stored_name = f"{category_id}__{safe_name}"
    full_path = os.path.join(pdir, stored_name)
    with open(full_path, "wb") as f:
        f.write(file_bytes)
    return os.path.relpath(full_path, _BASE).replace("\\", "/")


def read_uploaded_file(rel_path: str) -> bytes | None:
    if not rel_path:
        return None
    full = os.path.join(_BASE, rel_path)
    if not os.path.exists(full):
        return None
    with open(full, "rb") as f:
        return f.read()


def add_history(project: dict, name: str, email: str, summary: str):
    """Append a modification-history entry (mutates project in place)."""
    project.setdefault("history", []).append({
        "name": name.strip(),
        "email": email.strip(),
        "date": datetime.datetime.now().isoformat(timespec="seconds"),
        "summary": summary.strip(),
    })
