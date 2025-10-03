import pytest
import tempfile
import json
from unittest.mock import patch, MagicMock
from user_managment import Main
from bank import Bank

class TestUserManagement:
    @pytest.fixture
    def main_instance(self):
        """Create Main instance with temporary database"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump({}, f)
            temp_path = f.name
        
        main = Main()
        main.file = temp_path
        main.user_manager.file = temp_path
        
        yield main
        

        import os
        if os.path.exists(temp_path):
            os.unlink(temp_path)

    def test_main_initialization(self, main_instance):
        """Test Main class initialization"""
        assert main_instance.file is not None
        assert main_instance.accounts == {}
        assert main_instance.logged_in is False
        assert main_instance.user_info is None

    @patch('getpass.getpass')
    @patch('builtins.input')
    def test_create_account_success(self, mock_input, mock_getpass, main_instance):
        """Test successful account creation"""

        mock_input.side_effect = [
            "testuser",
            "09123456789",
            "1990-01-01",
            "1",
            "123456789",
            "1000.00",
            "Y"  
        ]
        mock_getpass.side_effect = [
            "password123",
            "bankpass" 
        ]
        
        
        with patch('uuid.uuid4') as mock_uuid:
            mock_uuid.return_value = "123e4567-e89b-12d3-a456-426614174000"
            
        
            with patch('user_managment.datetime') as mock_datetime:
                mock_datetime.now.return_value.strftime.return_value = "2024-01-01"
                
                result = main_instance.create_account()
        
        assert result is True
        assert "testuser" in main_instance.accounts

    @patch('builtins.input')
    def test_create_account_duplicate_username(self, mock_input, main_instance):
        """Test account creation with duplicate username"""
        
        main_instance.accounts = {"existinguser": {}}
        main_instance.user_manager.login = MagicMock(return_value=True)
        
        mock_input.return_value = "existinguser"
        
        result = main_instance.create_account()
        assert result is False

    @patch('getpass.getpass')
    @patch('builtins.input')
    def test_login_success(self, mock_input, mock_getpass, main_instance):
        """Test successful login"""
        
        user_data = {
            "Username": "testuser",
            "Password": "5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8",  
            "UUID": "123e4567-e89b-12d3-a456-426614174000",
            "Phone_num": "09123456789",
            "start_account": "2024-01-01",
            "birth_day": "1990-01-01",
            "counter": 0,
            "Bank": {
                "account": "123456789",
                "balance": "1000.00",
                "password": "bankpass"
            },
            "membership": "bronze"
        }
        
        main_instance.user_manager.login = MagicMock(return_value=user_data)
        
        mock_input.return_value = "testuser"
        mock_getpass.return_value = "password"
        
        result = main_instance.login()
        assert result is True
        assert main_instance.logged_in is True
        assert main_instance.user_info == user_data

    @patch('builtins.input')
    def test_login_user_not_found(self, mock_input, main_instance):
        """Test login with non-existent user"""
        main_instance.user_manager.login = MagicMock(return_value=False)
        mock_input.return_value = "nonexistent"
        
        result = main_instance.login()
        assert result is False
        assert main_instance.logged_in is False

    @patch('getpass.getpass')
    @patch('builtins.input')
    def test_change_password_success(self, mock_input, mock_getpass, main_instance):
        """Test successful password change"""
        
        main_instance.user_info = {
            "Username": "testuser",
            "Password": "5e884898da28047151d0e56f8dc6292773603d0d6aabbdd62a11ef721d1542d8",
            "UUID": "123e4567-e89b-12d3-a456-426614174000",
            "Phone_num": "09123456789",
            "start_account": "2024-01-01",
            "birth_day": "1990-01-01",
            "counter": 0,
            "Bank": {
                "account": "123456789",
                "balance": "1000.00",
                "password": "bankpass"
            },
            "membership": "bronze"
        }
        main_instance.logged_in = True
        
        mock_getpass.side_effect = [
            "password",  
            "newpassword123",
            "newpassword123" 
        ]
        
        main_instance.user_manager.change_password = MagicMock(return_value=True)
        
        result = main_instance.change_password()
        assert result is True

    def test_show_info(self, main_instance, capsys):
        """Test showing user information"""
        main_instance.user_info = {
            "Username": "testuser",
            "Password": "hashedpassword",
            "UUID": "123e4567-e89b-12d3-a456-426614174000",
            "Phone_num": "09123456789",
            "start_account": "2024-01-01",
            "birth_day": "1990-01-01",
            "counter": 0,
            "Bank": {
                "account": "123456789",
                "balance": "1000.00",
                "password": "bankpass"
            },
            "membership": "bronze"
        }
        
        main_instance.show_info()
        captured = capsys.readouterr()
        
        assert "testuser" in captured.out
        assert "09123456789" in captured.out
        assert "hashedpassword" not in captured.out  
        assert "Bank: Account: 123456789, Balance: $1000.00" in captured.out

    def test_main_menu_handler_exit(self, main_instance):
        """Test main menu exit option"""
        with pytest.raises(SystemExit):
            main_instance.main_menu_handler("0")

    def test_main_menu_handler_invalid_option(self, main_instance, capsys):
        """Test main menu with invalid option"""
        result = main_instance.main_menu_handler("99")
        captured = capsys.readouterr()
        
        assert result is False
        assert "Invalid option" in captured.out

    def test_dashboard_handler_logout(self, main_instance):
        """Test dashboard logout option"""
        main_instance.logged_in = True
        main_instance.user_info = {"Username": "testuser"}
        
        result = main_instance.dashboard_handler("0")
        
        assert result is True
        assert main_instance.logged_in is False
        assert main_instance.user_info is None

    def test_dashboard_handler_invalid_option(self, main_instance, capsys):
        """Test dashboard with invalid option"""
        main_instance.logged_in = True
        main_instance.user_info = {"Username": "testuser"}
        
        result = main_instance.dashboard_handler("99")
        captured = capsys.readouterr()
        
        assert result is False
        assert "Invalid option" in captured.out