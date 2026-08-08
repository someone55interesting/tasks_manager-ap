# ФАЙЛ: app/infrastructure/storage/local_storage.py
import os
import uuid
import aiofiles
from app.application.interfaces import StorageService
from app.domain.exceptions import InvalidFileSignatureError, FileTooLargeError

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
MAX_FILE_SIZE = 5 * 1024 * 1024

MAGIC_BYTES = {
    "png": b"\x89PNG\r\n\x1a\n",
    "jpg": b"\xff\xd8\xff",
    "jpeg": b"\xff\xd8\xff",
    "webp": b"RIFF",
}

class LocalStorageService(StorageService):
    def _validate_magic(self, ext: str, header: bytes) -> bool:
        if ext == "png": return header.startswith(MAGIC_BYTES["png"])
        if ext in ("jpg", "jpeg"): return header.startswith(MAGIC_BYTES["jpg"])
        if ext == "webp": return header[:4] == MAGIC_BYTES["webp"] and header[8:12] == b"WEBP"
        return False

    async def save_file(self, filename: str, file_obj) -> tuple[str, int]:
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        if ext not in MAGIC_BYTES:
            raise InvalidFileSignatureError("Extension not allowed")
        
        # Чтение хидера для magic bytes (передаем асинхронный генератор из роутера или читаем из file_obj)
        header = await file_obj.read(12)
        await file_obj.seek(0)
        
        if not self._validate_magic(ext, header):
            raise InvalidFileSignatureError("Invalid file signature")

        stored_name = f"{uuid.uuid4()}.{ext}"
        file_path = os.path.join(UPLOAD_DIR, stored_name)
        total_size = 0
        chunk_size = 64 * 1024

        async with aiofiles.open(file_path, "wb") as buffer:
            while True:
                chunk = await file_obj.read(chunk_size)
                if not chunk: break
                total_size += len(chunk)
                if total_size > MAX_FILE_SIZE:
                    break
                await buffer.write(chunk)

        if total_size > MAX_FILE_SIZE:
            os.remove(file_path)
            raise FileTooLargeError("File exceeds 5MB")

        return stored_name, total_size
