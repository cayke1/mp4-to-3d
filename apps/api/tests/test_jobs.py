import io
import pytest


async def _create_job(client) -> str:
    """Helper: faz upload de 1 chunk e retorna o job_id."""
    init_r = await client.post("/videos/upload", json={
        "filename": "tour.mp4",
        "size_bytes": 10,
        "total_chunks": 1,
    })
    video_id = init_r.json()["id"]

    await client.post(
        f"/videos/{video_id}/chunk",
        data={"chunk_index": "0"},
        files={"chunk": ("tour.mp4", io.BytesIO(b"x" * 10), "video/mp4")},
    )

    fin_r = await client.post(f"/videos/{video_id}/finalize")
    return fin_r.json()["id"]


@pytest.mark.asyncio
async def test_get_job(client):
    job_id = await _create_job(client)
    r = await client.get(f"/jobs/{job_id}")
    assert r.status_code == 200
    data = r.json()
    assert data["id"] == job_id
    assert data["status"] == "pending"
    assert data["progress"] == 0.0


@pytest.mark.asyncio
async def test_get_job_not_found(client):
    r = await client.get("/jobs/nonexistent")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_result_before_done(client):
    job_id = await _create_job(client)
    r = await client.get(f"/jobs/{job_id}/result")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_health(client):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
