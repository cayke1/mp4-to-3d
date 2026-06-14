import io
import pytest


@pytest.mark.asyncio
async def test_initiate_upload(client):
    r = await client.post("/videos/upload", json={
        "filename": "tour.mp4",
        "size_bytes": 1_000_000,
        "total_chunks": 1,
    })
    assert r.status_code == 200
    data = r.json()
    assert "id" in data
    assert data["status"] == "uploading"
    assert data["original_filename"] == "tour.mp4"
    assert data["total_chunks"] == 1


@pytest.mark.asyncio
async def test_get_video_not_found(client):
    r = await client.get("/videos/nonexistent-id")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_upload_chunk_and_finalize(client, tmp_path):
    # Inicia upload de 1 chunk
    init_r = await client.post("/videos/upload", json={
        "filename": "small.mp4",
        "size_bytes": 100,
        "total_chunks": 1,
    })
    video_id = init_r.json()["id"]

    # Envia chunk
    chunk_data = b"fake-video-bytes" * 10
    chunk_r = await client.post(
        f"/videos/{video_id}/chunk",
        data={"chunk_index": "0"},
        files={"chunk": ("small.mp4", io.BytesIO(chunk_data), "video/mp4")},
    )
    assert chunk_r.status_code == 200
    assert chunk_r.json()["received_chunk"] == 0

    # Finaliza
    fin_r = await client.post(f"/videos/{video_id}/finalize")
    assert fin_r.status_code == 200
    job = fin_r.json()
    assert "id" in job
    assert job["video_id"] == video_id
    assert job["status"] == "pending"


@pytest.mark.asyncio
async def test_chunk_upload_video_not_found(client):
    r = await client.post(
        "/videos/bad-id/chunk",
        data={"chunk_index": "0"},
        files={"chunk": ("x.mp4", io.BytesIO(b"data"), "video/mp4")},
    )
    assert r.status_code == 404
