from __future__ import annotations

from pathlib import Path

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8787
DEFAULT_BRANCH = "main"
DEFAULT_REPO_PATH = Path("/Users/spencer/code/sorter-v2-03")

SOURCE_AREAS = [
    ("sorter/backend", Path("software/sorter/backend")),
    ("sorter/frontend", Path("software/sorter/frontend")),
    ("sorter/scripts", Path("software/sorter/scripts")),
    ("hive", Path("software/hive")),
    ("sorteros", Path("software/sorteros")),
    ("training", Path("software/training")),
    ("firmware", Path("software/firmware/sorter_interface_firmware")),
]

DOCS_ROOT = Path("docs")
KICAD_ROOT = Path("electronics/KiCad")

EXCLUDED_DIR_NAMES = {
    ".git",
    ".jekyll-cache",
    ".pytest_cache",
    ".ruff_cache",
    ".svelte-kit",
    ".venv",
    ".vercel",
    "__pycache__",
    "calibration_assets",
    "dist",
    "logs",
    "mine",
    "node_modules",
}

EXCLUDED_FILE_NAMES = {
    "count_loc.py",
    "package-lock.json",
    "pnpm-lock.yaml",
    "uv.lock",
}

SOURCE_EXTENSIONS = {
    ".c",
    ".cpp",
    ".css",
    ".h",
    ".hpp",
    ".html",
    ".js",
    ".mako",
    ".py",
    ".sh",
    ".svelte",
    ".ts",
}

SPECIAL_FILE_NAMES = {
    "CMakeLists.txt",
    "Dockerfile.backend",
    "Dockerfile.frontend",
    "Dockerfile.install-test",
    "Makefile",
}

SPECIAL_FILE_LANGUAGES = {
    "CMakeLists.txt": "cmake",
    "Dockerfile.backend": "dockerfile",
    "Dockerfile.frontend": "dockerfile",
    "Dockerfile.install-test": "dockerfile",
    "Makefile": "makefile",
}

EXCLUDED_PATHS = {
    Path("software/firmware/sorter_interface_firmware/.pico-deps"),
    Path("software/firmware/sorter_interface_firmware/build-distribution"),
    Path("software/firmware/sorter_interface_firmware/build-distribution-v1"),
    Path("software/firmware/sorter_interface_firmware/build-distribution-v1-1"),
    Path("software/firmware/sorter_interface_firmware/build-distribution-v1-2"),
    Path("software/firmware/sorter_interface_firmware/build-feeder"),
    Path("software/firmware/sorter_interface_firmware/build-feeder-v1-1"),
    Path("software/hive/backend/data"),
    Path("software/sorter/backend/blob"),
    Path("software/sorter/backend/bundled_models"),
    Path("software/sorteros/build/cache"),
    Path("software/sorteros/build/out"),
}

DOCS_EXTENSIONS = {".md", ".html", ".yml", ".yaml", ".css", ".py", ".sh"}
DOCS_EXCLUDED_DIR_NAMES = {".jekyll-cache", "_site", "assets"}
KICAD_SOURCE_EXTENSIONS = {".kicad_pcb", ".kicad_pro", ".kicad_sch", ".kicad_sym"}

LANGUAGE_NAMES = {
    ".c": "c",
    ".cpp": "cpp",
    ".css": "css",
    ".h": "c/cpp headers",
    ".hpp": "c/cpp headers",
    ".html": "html",
    ".js": "javascript",
    ".mako": "mako",
    ".py": "python",
    ".sh": "shell",
    ".svelte": "svelte",
    ".ts": "typescript",
}
