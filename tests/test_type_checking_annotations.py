"""Tests for TYPE_CHECKING annotation handling.

Verifies that types imported inside `if TYPE_CHECKING:` blocks don't cause
runtime errors when used with FastAPI dependency injection.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator, Generator

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from .utils import needs_py310


@needs_py310
def test_type_checking_async_generator_dependency():
    """Test that AsyncGenerator imported in TYPE_CHECKING works with Depends."""
    app = FastAPI()

    async def get_client() -> AsyncGenerator[str]:
        yield "client"

    @app.get("/")
    async def root(client: str = Depends(get_client)):
        return {"client": client}

    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"client": "client"}


@needs_py310
def test_type_checking_generator_dependency():
    """Test that Generator imported in TYPE_CHECKING works with sync deps."""
    app = FastAPI()

    def get_db() -> Generator[str]:
        yield "db-connection"

    @app.get("/db")
    def read_db(db: str = Depends(get_db)):
        return {"db": db}

    client = TestClient(app)
    response = client.get("/db")
    assert response.status_code == 200
    assert response.json() == {"db": "db-connection"}


@needs_py310
def test_type_checking_return_annotation():
    """Test that TYPE_CHECKING imports in return annotations don't crash."""
    app = FastAPI()

    async def get_items() -> AsyncGenerator[str]:
        yield "item1"

    @app.get("/items")
    async def list_items(item: str = Depends(get_items)):
        return {"item": item}

    client = TestClient(app)
    response = client.get("/items")
    assert response.status_code == 200
    assert response.json() == {"item": "item1"}


@needs_py310
def test_type_checking_mixed_annotations():
    """Test mix of runtime-available and TYPE_CHECKING-only annotations."""
    app = FastAPI()

    async def get_value() -> AsyncGenerator[int]:
        yield 42

    @app.get("/mixed")
    async def mixed(
        name: str,
        value: int = Depends(get_value),
    ):
        return {"name": name, "value": value}

    client = TestClient(app)
    response = client.get("/mixed?name=test")
    assert response.status_code == 200
    assert response.json() == {"name": "test", "value": 42}


@needs_py310
def test_type_checking_no_deps_still_works():
    """Test that regular endpoints without TYPE_CHECKING deps are unaffected."""
    app = FastAPI()

    @app.get("/simple")
    async def simple(q: str = "default"):
        return {"q": q}

    client = TestClient(app)
    response = client.get("/simple")
    assert response.status_code == 200
    assert response.json() == {"q": "default"}
