import io

import pytest
from fastapi.testclient import TestClient

from app.main import app

CSV = (
    "name,age,city,joined\n"
    "ali khan,25,LAHORE,2024-01-05\n"
    "ali khan,25,LAHORE,2024-01-05\n"
    "sara,,karachi,05/02/2024\n"
    "bilal,900,Lahore,10 Mar 2024\n"
    "hina,31,KARACHI,2024-04-01\n"
)


@pytest.fixture
def client(tmp_path, monkeypatch):
    """TestClient + temp uploads folder (asli uploads/ ko haath nahi lagta)."""
    monkeypatch.setattr("app.utils.file_handler.UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr("app.api.routes.UPLOAD_DIR", str(tmp_path))
    return TestClient(app)


@pytest.fixture
def csv_file():
    return {"file": ("sample.csv", io.BytesIO(CSV.encode()), "text/csv")}
