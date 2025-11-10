import pytest
from httpx import AsyncClient

from app.models.product_model import Product


class TestProducts:
    """Test product endpoints."""

    @pytest.fixture
    async def test_product(self, test_db):
        """Create test product in database."""
        product = Product(
            name="Test Product",
            description="Test Description",
            price=99.99,
            quantity=10,
        )
        test_db.add(product)
        await test_db.commit()
        await test_db.refresh(product)
        return product

    @pytest.mark.asyncio
    async def test_get_products(self, client: AsyncClient, test_product):
        """Test getting list of products."""
        response = await client.get("/products/")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1  # At least test product should exist

        # Check if test product is in the list
        product_found = any(product["name"] == test_product.name for product in data)
        assert product_found

    @pytest.mark.asyncio
    async def test_get_products_pagination(self, client: AsyncClient, test_product):
        """Test getting products with pagination."""
        response = await client.get("/products/?skip=0&limit=1")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) <= 1

    @pytest.mark.asyncio
    async def test_create_product(self, client: AsyncClient):
        """Test creating a new product."""
        product_data = {
            "name": "New Product",
            "description": "New Description",
            "price": 199.99,
            "quantity": 5,
        }

        response = await client.post("/products/", json=product_data)

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == product_data["name"]
        assert data["description"] == product_data["description"]
        assert data["price"] == product_data["price"]
        assert data["quantity"] == product_data["quantity"]
        assert "id" in data

    @pytest.mark.asyncio
    async def test_get_product_by_id(self, client: AsyncClient, test_product):
        """Test getting product by ID."""
        response = await client.get(f"/products/{test_product.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_product.id
        assert data["name"] == test_product.name
        assert data["description"] == test_product.description
        assert data["price"] == test_product.price
        assert data["quantity"] == test_product.quantity

    @pytest.mark.asyncio
    async def test_get_product_not_found(self, client: AsyncClient):
        """Test getting non-existent product."""
        response = await client.get("/products/99999")

        assert response.status_code == 404
        assert "Product not found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_update_product(self, client: AsyncClient, test_product):
        """Test updating product."""
        update_data = {"name": "Updated Product", "price": 299.99, "quantity": 15}

        response = await client.put(f"/products/{test_product.id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["price"] == update_data["price"]
        assert data["quantity"] == update_data["quantity"]

    @pytest.mark.asyncio
    async def test_update_product_not_found(self, client: AsyncClient):
        """Test updating non-existent product."""
        update_data = {"name": "Updated Product"}

        response = await client.put("/products/99999", json=update_data)

        assert response.status_code == 404
        assert "Product not found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_delete_product(self, client: AsyncClient, test_product):
        """Test deleting product."""
        response = await client.delete(f"/products/{test_product.id}")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data

        # Verify product is deleted
        get_response = await client.get(f"/products/{test_product.id}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_product_not_found(self, client: AsyncClient):
        """Test deleting non-existent product."""
        response = await client.delete("/products/99999")

        assert response.status_code == 404
        assert "Product not found" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_create_product_invalid_data(self, client: AsyncClient):
        """Test creating product with invalid data."""
        product_data = {
            "name": "",  # Empty name
            "price": -10,  # Negative price
            "quantity": "invalid",  # Invalid quantity type
        }

        response = await client.post("/products/", json=product_data)

        assert response.status_code == 422  # Validation error
