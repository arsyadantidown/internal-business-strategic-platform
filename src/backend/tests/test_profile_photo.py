"""Test foto profil: PUT/DELETE /auth/me/photo dan photo_url di GET /auth/me.
GCS dipalsukan (FakeStorage di conftest), jadi tidak butuh kunci GCS."""

import io

import pytest

PHOTO_URL = "/api/v1/auth/me/photo"
ME_URL = "/api/v1/auth/me"

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 64


def photo(content: bytes, name: str = "foto.png", content_type: str = "image/png"):
    return {"file": (name, io.BytesIO(content), content_type)}


@pytest.mark.asyncio
async def test_me_without_photo_returns_null(client, no_role):
    res = await client.get(ME_URL, headers=no_role)
    assert res.status_code == 200
    assert res.json()["data"]["photo_url"] is None


@pytest.mark.asyncio
async def test_upload_photo_then_me_returns_url(client, no_role, fake_storage):
    res = await client.put(PHOTO_URL, headers=no_role, files=photo(PNG))
    assert res.status_code == 200, res.text
    url = res.json()["data"]["photo_url"]
    assert url.endswith(".png?signature=fake-preview")
    assert len(fake_storage.objects) == 1

    me = await client.get(ME_URL, headers=no_role)
    assert me.json()["data"]["photo_url"] == url


@pytest.mark.asyncio
async def test_replace_photo_removes_old_file(client, no_role, fake_storage):
    await client.put(PHOTO_URL, headers=no_role, files=photo(PNG))
    old_keys = set(fake_storage.objects)

    res = await client.put(PHOTO_URL, headers=no_role, files=photo(JPG, "b.jpg", "image/jpeg"))
    assert res.status_code == 200
    assert len(fake_storage.objects) == 1
    assert set(fake_storage.objects).isdisjoint(old_keys)
    assert res.json()["data"]["photo_url"].split("?")[0].endswith(".jpg")


@pytest.mark.asyncio
async def test_delete_photo(client, no_role, fake_storage):
    await client.put(PHOTO_URL, headers=no_role, files=photo(PNG))

    res = await client.delete(PHOTO_URL, headers=no_role)
    assert res.status_code == 200
    assert fake_storage.objects == {}

    me = await client.get(ME_URL, headers=no_role)
    assert me.json()["data"]["photo_url"] is None

    # Hapus lagi saat sudah tidak ada foto tetap sukses.
    again = await client.delete(PHOTO_URL, headers=no_role)
    assert again.status_code == 200


@pytest.mark.asyncio
async def test_reject_non_image(client, no_role, fake_storage):
    res = await client.put(
        PHOTO_URL, headers=no_role, files=photo(b"%PDF-1.4 bukan foto", "foto.png", "image/png")
    )
    assert res.status_code == 422
    assert fake_storage.objects == {}


@pytest.mark.asyncio
async def test_reject_too_large(client, no_role, fake_storage):
    big = PNG + b"\x00" * (2 * 1024 * 1024)
    res = await client.put(PHOTO_URL, headers=no_role, files=photo(big))
    assert res.status_code == 413
    assert fake_storage.objects == {}


@pytest.mark.asyncio
async def test_reject_empty(client, no_role):
    res = await client.put(PHOTO_URL, headers=no_role, files=photo(b""))
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_storage_down_returns_502_and_keeps_old_photo(client, no_role, fake_storage):
    await client.put(PHOTO_URL, headers=no_role, files=photo(PNG))
    before = (await client.get(ME_URL, headers=no_role)).json()["data"]["photo_url"]

    fake_storage.fail_upload = True
    res = await client.put(PHOTO_URL, headers=no_role, files=photo(JPG, "b.jpg", "image/jpeg"))
    assert res.status_code == 502

    after = (await client.get(ME_URL, headers=no_role)).json()["data"]["photo_url"]
    assert after == before


@pytest.mark.asyncio
async def test_requires_login(client):
    res = await client.put(PHOTO_URL, files=photo(PNG))
    assert res.status_code in (401, 403)
