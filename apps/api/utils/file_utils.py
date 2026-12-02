import os
import uuid
from fastapi import UploadFile

UPLOAD_DIR = "data/uploads"


def ensure_upload_dir():
    os.makedirs(UPLOAD_DIR, exist_ok=True)


def save_uploaded_file(file: UploadFile) -> tuple[str, str]:
    ensure_upload_dir()

    file_id = str(uuid.uuid4())
    extension = file.filename.split(".")[-1]
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}.{extension}")

    with open(file_path, "wb") as f:
        f.write(file.file.read())

    return file_path, file_id
