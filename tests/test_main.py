import pytest
from httpx import AsyncClient


class TestMainEndpoints:
    """Test cases cho main endpoints"""

    @pytest.mark.asyncio
    async def test_root_endpoint(self, async_client: AsyncClient):
        """Test root endpoint"""
        response = await async_client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "FastAPI Async with SQLAlchemy is running!"

    @pytest.mark.asyncio
    async def test_docs_endpoint(self, async_client: AsyncClient):
        """Test docs endpoint accessibility"""
        response = await async_client.get("/docs")

        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_openapi_schema(self, async_client: AsyncClient):
        """Test OpenAPI schema endpoint"""
        response = await async_client.get("/openapi.json")

        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "info" in data
        assert "paths" in data
