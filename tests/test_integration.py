import pytest
from httpx import AsyncClient


class TestIntegration:
    """Integration tests - test complete workflows."""

    @pytest.mark.asyncio
    async def test_complete_user_workflow(self, client: AsyncClient):
        """Test complete user registration and login workflow."""

        # Step 1: Register a new user
        register_data = {
            "username": "integrationuser",
            "email": "integration@example.com",
            "password": "password123",
        }

        register_response = await client.post("/auth/register", json=register_data)
        assert register_response.status_code == 201

        # Step 2: Login with the new user
        login_data = {"username": "integrationuser", "password": "password123"}

        login_response = await client.post("/auth/login", json=login_data)
        assert login_response.status_code == 200

        token_data = login_response.json()
        assert "access_token" in token_data

        # Step 3: Use token to get current user info
        headers = {"Authorization": f"Bearer {token_data['access_token']}"}
        me_response = await client.get("/auth/me", headers=headers)

        assert me_response.status_code == 200
        user_data = me_response.json()
        assert user_data["username"] == "integrationuser"
        assert user_data["email"] == "integration@example.com"

    @pytest.mark.asyncio
    async def test_complete_product_workflow(self, client: AsyncClient):
        """Test complete product CRUD workflow."""

        # Step 1: Create a product
        product_data = {
            "name": "Integration Product",
            "description": "Product for integration testing",
            "price": 99.99,
            "quantity": 10,
        }

        create_response = await client.post("/products/", json=product_data)
        assert create_response.status_code == 200

        created_product = create_response.json()
        product_id = created_product["id"]

        # Step 2: Get the product by ID
        get_response = await client.get(f"/products/{product_id}")
        assert get_response.status_code == 200

        retrieved_product = get_response.json()
        assert retrieved_product["name"] == product_data["name"]

        # Step 3: Update the product
        update_data = {"name": "Updated Integration Product", "price": 149.99}

        update_response = await client.put(f"/products/{product_id}", json=update_data)
        assert update_response.status_code == 200

        updated_product = update_response.json()
        assert updated_product["name"] == update_data["name"]
        assert updated_product["price"] == update_data["price"]

        # Step 4: Get all products (should include our product)
        list_response = await client.get("/products/")
        assert list_response.status_code == 200

        products = list_response.json()
        assert any(p["id"] == product_id for p in products)

        # Step 5: Delete the product
        delete_response = await client.delete(f"/products/{product_id}")
        assert delete_response.status_code == 200

        # Step 6: Verify product is deleted
        get_deleted_response = await client.get(f"/products/{product_id}")
        assert get_deleted_response.status_code == 404

    @pytest.mark.asyncio
    async def test_auth_middleware_protection(self, client: AsyncClient):
        """Test that middleware properly protects endpoints."""

        # Test that /auth/me requires authentication
        response = await client.get("/auth/me")
        assert response.status_code == 401
        assert "Authorization header missing" in response.json()["detail"]

        # Test that public endpoints work without authentication
        public_endpoints = [
            "/",
            "/auth/register",
            "/auth/login",
            "/products/",
            "/users/",
        ]

        for endpoint in public_endpoints:
            if endpoint == "/auth/register":
                response = await client.post(
                    endpoint,
                    json={
                        "username": "test",
                        "email": "test@test.com",
                        "password": "test",
                    },
                )
                # This might fail due to validation, but should not be 401
                assert response.status_code != 401
            elif endpoint == "/auth/login":
                response = await client.post(
                    endpoint, json={"username": "test", "password": "test"}
                )
                # This might fail due to wrong credentials, but should not be 401 due to missing auth
                assert (
                    response.status_code != 401
                    or "Authorization header missing"
                    not in response.json().get("detail", "")
                )
            else:
                response = await client.get(endpoint)
                # Should not get 401 due to missing authorization
                assert (
                    response.status_code != 401
                    or "Authorization header missing"
                    not in response.json().get("detail", "")
                )

    @pytest.mark.asyncio
    async def test_error_handling(self, client: AsyncClient):
        """Test error handling across different endpoints."""

        # Test 404 errors
        response = await client.get("/users/99999")
        assert response.status_code == 404

        response = await client.get("/products/99999")
        assert response.status_code == 404

        # Test validation errors
        response = await client.post(
            "/auth/register",
            json={
                "username": "",  # Empty username
                "email": "invalid-email",  # Invalid email
                "password": "",  # Empty password
            },
        )
        assert response.status_code == 422

        # Test duplicate registration
        user_data = {
            "username": "duplicate_test",
            "email": "duplicate@test.com",
            "password": "password123",
        }

        # First registration should succeed
        response1 = await client.post("/auth/register", json=user_data)
        assert response1.status_code == 201

        # Second registration with same email should fail
        response2 = await client.post("/auth/register", json=user_data)
        assert response2.status_code == 400
        assert "Email already registered" in response2.json()["detail"]
