# ФАЙЛ: ./tests/test_uploads.py
import os
import pytest
from httpx import AsyncClient

@pytest.fixture(autouse=True)
def override_upload_dir(tmp_path, monkeypatch):
    import app.infrastructure.storage.local_storage
    monkeypatch.setattr(app.infrastructure.storage.local_storage, "UPLOAD_DIR", str(tmp_path))
    yield

async def test_upload_valid_png(authorized_client: AsyncClient):
    task_response = await authorized_client.post("/api/v1/tasks/", json={"title": "Design", "description": "Logo", "is_done": False})
    task_id = task_response.json()["id"]

    valid_png_signature = b"\x89PNG\r\n\x1a\n"
    fake_image_content = valid_png_signature + b"fake_pixel_data_here"
    files = {"file": ("logo.png", fake_image_content, "image/png")}

    response = await authorized_client.post(f"/api/v1/tasks/{task_id}/upload", files=files)

    assert response.status_code == 200
    data = response.json()
    assert data["original_name"] == "logo.png"
    assert data["size"] == len(fake_image_content)

async def test_upload_spoofed_file_magic_bytes_protection(authorized_client: AsyncClient):
    task_response = await authorized_client.post("/api/v1/tasks/", json={"title": "Hack", "description": "Sec", "is_done": False})
    task_id = task_response.json()["id"]

    malicious_content = b"import os; os.system('rm -rf /')"
    files = {"file": ("exploit.jpg", malicious_content, "image/jpeg")}

    response = await authorized_client.post(f"/api/v1/tasks/{task_id}/upload", files=files)
    assert response.status_code == 400
    assert "Invalid file signature" in response.json()["detail"]

async def test_upload_to_others_task(authorized_client: AsyncClient, client: AsyncClient):
    await client.post("/api/v1/auth/register", json={"username": "victim", "password": "123"})
    login_resp = await client.post("/api/v1/auth/login", data={"username": "victim", "password": "123"})
    victim_token = login_resp.json()["access_token"]
    
    task_resp = await client.post("/api/v1/tasks/", json={"title": "Victims task", "description": "Secret", "is_done": False}, headers={"Authorization": f"Bearer {victim_token}"})
    victim_task_id = task_resp.json()["id"]

    valid_png_signature = b"\x89PNG\r\n\x1a\n"
    files = {"file": ("test.png", valid_png_signature, "image/png")}
    
    response = await authorized_client.post(f"/api/v1/tasks/{victim_task_id}/upload", files=files)
    assert response.status_code == 403
