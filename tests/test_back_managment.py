import pytest
import json
from back_managment import UserManagement

class TestUserManagement:
    def test_save_file_success(self, user_management, sample_user_data):
        """Test successful user save"""
        account_data = {"testuser": sample_user_data}
        result = user_management.save_file(account_data)
        assert result is True
        
        with open(user_management.file, 'r') as f:
            data = json.load(f)
            assert "testuser" in data
            assert data["testuser"]["Username"] == "testuser"

    def test_save_file_duplicate_user(self, user_management, sample_user_data):
        """Test saving duplicate user"""
        account_data = {"testuser": sample_user_data}
        user_management.save_file(account_data)
        
        result = user_management.save_file(account_data)
        assert result is False

    def test_edit_account_success(self, user_management, sample_user_data):
        """Test successful account edit"""
        
        account_data = {"olduser": sample_user_data}
        user_management.save_file(account_data)
        
        
        sample_user_data["Username"] = "newuser"
        new_account_data = {"newuser": sample_user_data}
        result = user_management.edit_account("olduser", "newuser", new_account_data)
        assert result is True
        
        
        with open(user_management.file, 'r') as f:
            data = json.load(f)
            assert "olduser" not in data
            assert "newuser" in data

    def test_change_password_success(self, user_management, sample_user_data):
        """Test successful password change"""
        account_data = {"testuser": sample_user_data}
        user_management.save_file(account_data)
        
        
        sample_user_data["Password"] = "newhashedpassword"
        new_account_data = {"testuser": sample_user_data}
        result = user_management.change_password("testuser", new_account_data)
        assert result is True
        
        
        with open(user_management.file, 'r') as f:
            data = json.load(f)
            assert data["testuser"]["Password"] == "newhashedpassword"

    def test_login_success(self, user_management, sample_user_data):
        """Test successful login"""
        account_data = {"testuser": sample_user_data}
        user_management.save_file(account_data)
        
        result = user_management.login("testuser")
        assert result == sample_user_data

    def test_login_user_not_found(self, user_management):
        """Test login with non-existent user"""
        result = user_management.login("nonexistent")
        assert result is False

    def test_load_user_info_success(self, user_management, sample_user_data):
        """Test successful user info loading"""
        account_data = {"testuser": sample_user_data}
        user_management.save_file(account_data)
        
        result = user_management.load_user_info("testuser")
        assert result == sample_user_data

    def test_load_user_info_not_found(self, user_management):
        """Test loading non-existent user info"""
        result = user_management.load_user_info("nonexistent")
        assert result is False