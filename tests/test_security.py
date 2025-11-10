from app.auth.jwt_handler import create_access_token, verify_access_token
from app.auth.security import hash_password, verify_password


class TestSecurity:
    """Test security functions."""

    def test_hash_password(self):
        """Test password hashing."""
        password = "testpassword123"
        hashed = hash_password(password)

        # Hash should be different from original password
        assert hashed != password

        # Hash should be a string
        assert isinstance(hashed, str)

        # Hash should not be empty
        assert len(hashed) > 0

    def test_verify_password_correct(self):
        """Test password verification with correct password."""
        password = "testpassword123"
        hashed = hash_password(password)

        # Verification should succeed
        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password."""
        password = "testpassword123"
        wrong_password = "wrongpassword"
        hashed = hash_password(password)

        # Verification should fail
        assert verify_password(wrong_password, hashed) is False

    def test_different_passwords_different_hashes(self):
        """Test that different passwords produce different hashes."""
        password1 = "password1"
        password2 = "password2"

        hash1 = hash_password(password1)
        hash2 = hash_password(password2)

        # Hashes should be different
        assert hash1 != hash2

    def test_same_password_different_hashes(self):
        """Test that same password produces different hashes (salt)."""
        password = "testpassword123"

        hash1 = hash_password(password)
        hash2 = hash_password(password)

        # Hashes should be different due to salt
        assert hash1 != hash2

        # But both should verify correctly
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True


class TestJWT:
    """Test JWT token functions."""

    def test_create_access_token(self):
        """Test JWT token creation."""
        data = {"sub": "test@example.com", "username": "testuser"}
        token = create_access_token(data)

        # Token should be a string
        assert isinstance(token, str)

        # Token should not be empty
        assert len(token) > 0

        # Token should have JWT format (3 parts separated by dots)
        parts = token.split(".")
        assert len(parts) == 3

    def test_verify_access_token_valid(self):
        """Test JWT token verification with valid token."""
        data = {"sub": "test@example.com", "username": "testuser"}
        token = create_access_token(data)

        # Verification should succeed
        payload = verify_access_token(token)
        assert payload is not None
        assert payload["sub"] == data["sub"]
        assert payload["username"] == data["username"]
        assert "exp" in payload  # Expiration should be added

    def test_verify_access_token_invalid(self):
        """Test JWT token verification with invalid token."""
        invalid_token = "invalid.token.here"

        # Verification should fail
        payload = verify_access_token(invalid_token)
        assert payload is None

    def test_verify_access_token_malformed(self):
        """Test JWT token verification with malformed token."""
        malformed_token = "not-a-jwt-token"

        # Verification should fail
        payload = verify_access_token(malformed_token)
        assert payload is None

    def test_token_contains_expiration(self):
        """Test that created token contains expiration."""
        data = {"sub": "test@example.com"}
        token = create_access_token(data)
        payload = verify_access_token(token)

        assert payload is not None
        assert "exp" in payload
        assert isinstance(payload["exp"], int)

    def test_different_data_different_tokens(self):
        """Test that different data produces different tokens."""
        data1 = {"sub": "user1@example.com"}
        data2 = {"sub": "user2@example.com"}

        token1 = create_access_token(data1)
        token2 = create_access_token(data2)

        # Tokens should be different
        assert token1 != token2

        # Both should be valid and contain correct data
        payload1 = verify_access_token(token1)
        payload2 = verify_access_token(token2)

        assert payload1["sub"] == data1["sub"]
        assert payload2["sub"] == data2["sub"]
