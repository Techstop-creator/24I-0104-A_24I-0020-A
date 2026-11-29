"""
LIFELINE Phase 2 Submission Packager
Creates the final compliant ZIP archive: 24I-0104-A_24I-0020-A.zip
Strictly includes all required Phase 2 deliverables and excludes build scripts and caches.

Authors: Irtaza Shahid (24I-0104) & Muhammad Harris (24I-0020) | Section AI-A | BS AI
"""

import os
import zipfile

ZIP_NAME = "24I-0104-A_24I-0020-A.zip"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _add_tree(z, subdir, allowed_exts):
    target_dir = os.path.join(BASE_DIR, subdir)
    if not os.path.exists(target_dir):
        return
    for root, dirs, files in os.walk(target_dir):
        dirs[:] = [d for d in sorted(dirs) if d != "__pycache__"]
        for fname in sorted(files):
            if fname.endswith(allowed_exts):
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, BASE_DIR)
                z.write(full_path, arcname=rel_path)


def create_zip():
    print(f"Packaging Phase 2 submission: {ZIP_NAME}...")
    with zipfile.ZipFile(ZIP_NAME, "w", zipfile.ZIP_DEFLATED) as z:
        # Root required deliverables
        root_files = [
            "README.md",
            "prediction_log.md",
            "report.pdf",
            "cases.xlsx",
            "repository.txt",
            "members.txt",
        ]
        for rf in root_files:
            fpath = os.path.join(BASE_DIR, rf)
            if not os.path.exists(fpath):
                raise FileNotFoundError(f"Required deliverable missing: {rf}")
            z.write(fpath, arcname=rf)

        # Core Phase 2 directories
        _add_tree(z, "src", (".py", ".md"))
        _add_tree(z, "tests", (".py", ".md"))
        _add_tree(z, "results", (".csv", ".xlsx", ".png", ".md", ".txt"))

        # Reproducibility directories from Phase 1
        _add_tree(z, "generator", (".py", ".md", ".txt"))
        _add_tree(z, "validator", (".py", ".md", ".txt", ".xlsx"))

    print(f"Archive {ZIP_NAME} created successfully!")
    with zipfile.ZipFile(ZIP_NAME, "r") as z:
        infos = z.infolist()
        total_bytes = sum(i.file_size for i in infos)
        print(f"Total files: {len(infos)}, Uncompressed size: {total_bytes / (1024*1024):.2f} MB")


if __name__ == "__main__":
    create_zip()
