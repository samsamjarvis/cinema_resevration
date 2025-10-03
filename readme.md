# User Management System with Banking and Cinema Reservation

A comprehensive Python application for user management, banking operations, and cinema reservations.

## Features

- User account creation and management
- Secure password hashing with SHA-256
- Bank account integration with deposit/withdrawal functionality
- Cinema ticket reservation system
- Membership tiers with discounts
- Comprehensive logging system
- JSON-based data storage

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt

## Admin pannel:

python cinema_reservation.py add_movie --title "Movie Title" --director "Director Name" --duration 120 --show_times "10:00" "14:00" "18:00" --capacity 100

## testing 

pytest -v

## show movie

windows : python cinema_reservation.py list_movies
linux : python3 cinema_reservation.py list_movies