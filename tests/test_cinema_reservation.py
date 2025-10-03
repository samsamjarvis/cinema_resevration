import pytest
import tempfile
import json
from decimal import Decimal
from cinema_reservation import CinemaReservation

class TestCinemaReservation:
    @pytest.fixture
    def cinema_with_temp_files(self):
        """Create CinemaReservation with temporary files"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as movies_file:
            json.dump([], movies_file)
            movies_path = movies_file.name
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as reservations_file:
            json.dump({}, reservations_file)
            reservations_path = reservations_file.name
        
        cinema = CinemaReservation(movies_path, reservations_path)
        
        yield cinema
        

        import os
        os.unlink(movies_path)
        os.unlink(reservations_path)

    def test_add_movie(self, cinema_with_temp_files):
        """Test adding a new movie"""
        movie_id = cinema_with_temp_files.add_movie(
            "Test Movie", "Test Director", 120, ["10:00", "14:00"], 100
        )
        assert movie_id == "1"
        assert len(cinema_with_temp_files.movies) == 1
        assert cinema_with_temp_files.movies[0]["title"] == "Test Movie"

    def test_count_reservations(self, cinema_with_temp_files):
        """Test counting reservations"""

        cinema_with_temp_files.add_movie("Test Movie", "Test Director", 120, ["10:00"], 100)
        

        cinema_with_temp_files.reservations["user1"] = [{
            "movie_id": "1",
            "show_time": "10:00",
            "tickets_count": 2,
            "reservation_time": "2024-01-01 10:00:00",
            "final_price": "30.00"
        }]
        
        count = cinema_with_temp_files.count_reservations("1", "10:00")
        assert count == 2

    def test_apply_membership_discount_gold(self, cinema_with_temp_files):
        """Test gold membership discount"""
        user_info = {"membership": "gold"}
        final_price = cinema_with_temp_files.apply_membership_discount(
            user_info, 2, Decimal("15.00")
        )
        assert final_price == Decimal("15.00")  # 50% discount

    def test_apply_membership_discount_silver(self, cinema_with_temp_files):
        """Test silver membership discount"""
        user_info = {"membership": "silver"}
        final_price = cinema_with_temp_files.apply_membership_discount(
            user_info, 2, Decimal("15.00")
        )
        assert final_price == Decimal("24.00")  # 20% discount

    def test_apply_membership_discount_bronze(self, cinema_with_temp_files):
        """Test bronze membership discount"""
        user_info = {"membership": "bronze"}
        final_price = cinema_with_temp_files.apply_membership_discount(
            user_info, 2, Decimal("15.00")
        )
        assert final_price == Decimal("30.00")  # No discount

    def test_make_reservation_success(self, cinema_with_temp_files):
        """Test successful reservation"""
        # Add a movie first
        cinema_with_temp_files.add_movie("Test Movie", "Test Director", 120, ["10:00"], 100)
        
        user_info = {"membership": "bronze"}
        success, message = cinema_with_temp_files.make_reservation(
            "testuser", user_info, "1", "10:00", 2
        )
        
        assert success is True
        assert "Reservation successful" in message
        assert "testuser" in cinema_with_temp_files.reservations

    def test_make_reservation_movie_not_found(self, cinema_with_temp_files):
        """Test reservation with non-existent movie"""
        user_info = {"membership": "bronze"}
        success, message = cinema_with_temp_files.make_reservation(
            "testuser", user_info, "999", "10:00", 2
        )
        
        assert success is False
        assert "Movie not found" in message

    def test_make_reservation_insufficient_seats(self, cinema_with_temp_files):
        """Test reservation with insufficient seats"""

        cinema_with_temp_files.add_movie("Test Movie", "Test Director", 120, ["10:00"], 1)
        
        user_info = {"membership": "bronze"}
        success, message = cinema_with_temp_files.make_reservation(
            "testuser", user_info, "1", "10:00", 2
        )
        
        assert success is False
        assert "seats available" in message

    def test_show_user_reservations_no_reservations(self, cinema_with_temp_files, capsys):
        """Test showing reservations when user has none"""
        cinema_with_temp_files.show_user_reservations("testuser")
        captured = capsys.readouterr()
        assert "No reservations found" in captured.out

    def test_show_user_reservations_with_reservations(self, cinema_with_temp_files, capsys):
        """Test showing user reservations"""

        cinema_with_temp_files.add_movie("Test Movie", "Test Director", 120, ["10:00"], 100)
        cinema_with_temp_files.reservations["testuser"] = [{
            "movie_id": "1",
            "show_time": "10:00",
            "tickets_count": 2,
            "reservation_time": "2024-01-01 10:00:00",
            "final_price": "30.00"
        }]
        
        cinema_with_temp_files.show_user_reservations("testuser")
        captured = capsys.readouterr()
        assert "Test Movie" in captured.out
        assert "10:00" in captured.out