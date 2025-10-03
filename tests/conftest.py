import pytest
import json
import tempfile
import os
from decimal import Decimal
from bank import Bank
from back_managment import UserManagement
from cinema_reservation import CinemaReservation

@pytest.fixture
def temp_db():
    """Create temporary database file"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump({}, f)
        temp_path = f.name
    
    yield temp_path
    
    if os.path.exists(temp_path):
        os.unlink(temp_path)

@pytest.fixture
def sample_user_data():
    return {
        "Username": "testuser",
        "Password": "hashedpassword123",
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

@pytest.fixture
def bank_instance():
    return Bank("123456789", Decimal("1000.00"), "bankpass")

@pytest.fixture
def user_management(temp_db):
    return UserManagement(temp_db)

@pytest.fixture
def cinema_reservation():
    return CinemaReservation()

@pytest.fixture
def sample_movie_data():
    return {
        "id": "1",
        "title": "Test Movie",
        "director": "Test Director",
        "duration": 120,
        "show_times": ["10:00", "14:00", "18:00"],
        "capacity": 100
    }