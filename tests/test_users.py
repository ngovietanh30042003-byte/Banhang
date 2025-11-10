import pytest
from httpx import AsyncClient


class TestUsers:
    """Test user endpoints."""

    @pytest.mark.asyncio
    async def test_get_users(self, client: AsyncClient, test_user):
        """Test getting list of users."""
        response = await client.get("/users/")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1  # At least test user should exist

        # Check if test user is in the list
        user_found = any(user["email"] == test_user.email for user in data)
        assert user_found

    @pytest.mark.asyncio
    async def test_get_users_pagination(self, client: AsyncClient, test_user):
        """Test getting users with pagination."""
        response = await client.get("/users/?skip=0&limit=1")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 1

    @pytest.mark.asyncio
    async def test_create_user(self, client: AsyncClient):
        """Test creating a new user."""
        user_data = {
            "username": "createuser",
            "email": "create@example.com",
            "password": "password123",
        }

        response = await client.post("/users/", json=user_data)

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == user_data["username"]
        assert data["email"] == user_data["email"]
        assert "password" not in data  # Password should not be exposed
        assert "id" in data

    @pytest.mark.asyncio
    async def test_get_user_by_id(self, client: AsyncClient, test_user):
        """Test getting user by ID."""
        response = await client.get(f"/users/{test_user.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id
        assert data["username"] == test_user.username
        assert data["email"] == test_user.email
        assert "password" not in data

    @pytest.mark.asyncio
    async def test_get_user_not_found(self, client: AsyncClient):
        """Test getting non-existent user."""
        response = await client.get("/users/99999")

        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_update_user(self, client: AsyncClient, test_user):
        """Test updating user."""
        update_data = {"username": "updateduser", "email": "updated@example.com"}

        response = await client.put(f"/users/{test_user.id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["username"] == update_data["username"]
        assert data["email"] == update_data["email"]

    @pytest.mark.asyncio
    async def test_update_user_not_found(self, client: AsyncClient):
        """Test updating non-existent user."""
        update_data = {"username": "updateduser"}

        response = await client.put("/users/99999", json=update_data)

        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_delete_user(self, client: AsyncClient, test_user):
        """Test deleting user."""
        response = await client.delete(f"/users/{test_user.id}")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data

        # Verify user is deleted
        get_response = await client.get(f"/users/{test_user.id}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_user_not_found(self, client: AsyncClient):
        """Test deleting non-existent user."""
        response = await client.delete("/users/99999")

        assert response.status_code == 404
        assert "User not found" in response.json()["detail"]
