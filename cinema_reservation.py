import json
import os
import argparse
from datetime import datetime
from decimal import Decimal

class CinemaReservation:
    def __init__(self, movies_file="movies.json", reservations_file="reservations.json"):
        self.movies_file = movies_file
        self.reservations_file = reservations_file
        self.movies = self.load_movies()
        self.reservations = self.load_reservations()

    def load_movies(self):
        if os.path.exists(self.movies_file):
            with open(self.movies_file, "r") as file:
                try:
                    return json.load(file)
                except json.JSONDecodeError:
                    return []
        return []

    def load_reservations(self):
        if os.path.exists(self.reservations_file):
            with open(self.reservations_file, "r") as file:
                try:
                    return json.load(file)
                except json.JSONDecodeError:
                    return {}
        return {}

    def save_movies(self):
        with open(self.movies_file, "w") as file:
            json.dump(self.movies, file, indent=2)

    def save_reservations(self):
        with open(self.reservations_file, "w") as file:
            json.dump(self.reservations, file, indent=2)

    def add_movie(self, title, director, duration, show_times, capacity):
        movie_id = str(len(self.movies) + 1)
        movie = {
            "id": movie_id,
            "title": title,
            "director": director,
            "duration": duration,
            "show_times": show_times,
            "capacity": capacity
        }
        self.movies.append(movie)
        self.save_movies()
        return movie_id

    def show_movies(self):
        print("\nAvailable Movies:")
        print("=" * 60)
        for movie in self.movies:
            print(f"{movie['id']}. {movie['title']} ({movie['director']}) - {movie['duration']}min")
            for show_time in movie['show_times']:
                available_seats = movie['capacity'] - self.count_reservations(movie['id'], show_time)
                print(f"   {show_time} - Available seats: {available_seats}")
        print("=" * 60)

    def count_reservations(self, movie_id, show_time):
        count = 0
        for user, reservations in self.reservations.items():
            for reservation in reservations:
                if reservation['movie_id'] == movie_id and reservation['show_time'] == show_time:
                    count += reservation['tickets_count']
        return count

    def apply_membership_discount(self, user_info, tickets_count, base_price):
        membership_type = user_info.get('membership', 'bronze')
        
        if membership_type == 'gold':
            discount = Decimal('0.5')
            print("Gold membership: 50% discount applied + free energy drink!")
        elif membership_type == 'silver':
            discount = Decimal('0.8')
            print("Silver membership: 20% discount applied!")
        else:
            discount = Decimal('1.0')
            print("Bronze membership: No discount applied.")
        
        final_price = base_price * discount * tickets_count
        return final_price

    def make_reservation(self, username, user_info, movie_id, show_time, tickets_count):
        movie = next((m for m in self.movies if m['id'] == movie_id), None)
        if not movie:
            return False, "Movie not found"
        
        if show_time not in movie['show_times']:
            return False, "Show time not available"
        
        available_seats = movie['capacity'] - self.count_reservations(movie_id, show_time)
        if tickets_count > available_seats:
            return False, f"Only {available_seats} seats available"
        
        base_price = Decimal('15.0') 
        final_price = self.apply_membership_discount(user_info, tickets_count, base_price)
        
        reservation = {
            "movie_id": movie_id,
            "show_time": show_time,
            "tickets_count": tickets_count,
            "reservation_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "final_price": str(final_price)
        }
        
        if username not in self.reservations:
            self.reservations[username] = []
        
        self.reservations[username].append(reservation)
        self.save_reservations()
        
        return True, f"Reservation successful for {movie['title']} at {show_time}. Price: ${final_price}"

    def show_user_reservations(self, username):
        if username not in self.reservations or not self.reservations[username]:
            print("No reservations found")
            return
        
        print(f"\nReservations for {username}:")
        print("=" * 60)
        for i, reservation in enumerate(self.reservations[username], 1):
            movie = next((m for m in self.movies if m['id'] == reservation['movie_id']), None)
            if movie:
                print(f"{i}. {movie['title']} at {reservation['show_time']}")
                print(f"   Tickets: {reservation['tickets_count']} - Price: ${reservation['final_price']}")
        print("=" * 60)

def admin_panel():
    cinema = CinemaReservation()
    
    parser = argparse.ArgumentParser(description="Cinema Admin Panel")
    subparsers = parser.add_subparsers(dest="command")
    
    add_parser = subparsers.add_parser("add_movie", help="Add a new movie")
    add_parser.add_argument("--title", required=True, help="Movie title")
    add_parser.add_argument("--director", required=True, help="Movie director")
    add_parser.add_argument("--duration", type=int, required=True, help="Movie duration in minutes")
    add_parser.add_argument("--show_times", nargs="+", required=True, help="Show times (e.g., 10:00 14:00 18:00)")
    add_parser.add_argument("--capacity", type=int, required=True, help="Theater capacity")
    
    subparsers.add_parser("list_movies", help="List all movies")
    
    args = parser.parse_args()
    
    if args.command == "add_movie":
        movie_id = cinema.add_movie(args.title, args.director, args.duration, args.show_times, args.capacity)
        print(f"Movie added with ID: {movie_id}")
    elif args.command == "list_movies":
        cinema.show_movies()
    else:
        parser.print_help()

if __name__ == "__main__":
    admin_panel()