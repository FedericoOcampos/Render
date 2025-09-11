import os
import time
import httpx
import pytest

API_URL = os.environ.get("API_URL", "http://localhost:8000")


def wait_for_api(timeout: float = 15.0):
    start = time.time()
    while time.time() - start < timeout:
        try:
            r = httpx.get(f"{API_URL}/list", timeout=1.0)
            if r.status_code == 200:
                return
        except Exception:
            pass
        time.sleep(0.5)
    pytest.skip("API not available at {API_URL}")


def test_add_and_get_list():
    wait_for_api()
    # clear list
    r = httpx.post(f"{API_URL}/list/clear")
    assert r.status_code in (204, 200, 201)

    # add an item
    r = httpx.post(f"{API_URL}/list", json={"value": "test-value"})
    assert r.status_code == 201

    # get list
    r = httpx.get(f"{API_URL}/list")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert "test-value" in data["items"]
