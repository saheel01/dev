import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    db_file = tmp_path / "test.db"
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{db_file}",
    })
    yield app


@pytest.fixture
def client(app):
    return app.test_client()
