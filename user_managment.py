from cinema_reservation import CinemaReservation
from datetime import datetime
from decimal import Decimal
import back_managment
from bank import Bank
import getpass
import logging
import hashlib
import uuid
import sys

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log", encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class Main:
    def __init__(self):
        self.file = "database.json"
        self.account_info = []
        self.dictionary_keys = ["Username", "Password", "UUID", "Phone_num", "start_account", "birth_day", "counter", "Bank", "membership"]
        self.accounts = {}
        self.cinema = CinemaReservation()
        self.user_info = None
        self.user_manager = back_managment.UserManagement()
        self.user_manager.file = self.file
        self.logged_in = False
        
        logger.info("Application initialized")

    def display_menu(self):
        """Display menu without login"""
        print("\n" + "="*40)
        print("          CINEMA MANAGEMENT SYSTEM")
        print("="*40)
        print("1. Create Account")
        print("2. Login")
        print("0. Exit")
        print("="*40)

    def account_menu(self):
        """Display user menu after login"""
        print("\n" + "="*40)
        print("          USER DASHBOARD")
        print("="*40)
        print("1. Show your information")
        print("2. Edit information")
        print("3. Change password")
        print("4. Make cinema reservation")
        print("5. View my reservations")
        print("6. Upgrade membership")
        print("7. Deposit to bank account")
        print("8. Check bank balance")
        print("0. Logout")
        print("="*40)

    def create_account(self):
        """Create a new account without duplication"""
        try:
            self.account_info = []
            
            username = input("Enter username: ")
            logger.info(f"User attempting to create account with username: {username}")

            while not username:
                username = input("Please enter a username: ")

            if self.user_manager.login(username):
                logger.warning(f"Username already exists: {username}")
                print(f"User '{username}' already exists.")
                return False

            password = getpass.getpass("Enter password: ").encode()
            phone = input("Enter phone number: ")
            final_phone = phone if phone else None
            user_uuid = str(uuid.uuid4())
            

            hash_pass = hashlib.sha256()
            hash_pass.update(password)
            hashed_password = hash_pass.hexdigest()
            

            birthday = input('''Please enter your birthday (format: YYYY-MM-DD)\nExample: 2002-05-01: ''')
            
            while birthday:
                if not birthday:
                    birthday = input('''Please enter your birthday (format: YYYY-MM-DD)\nExample: 2002-05-01: ''')
                elif len(birthday) == 10:
                    try:
                        datetime.strptime(birthday, '%Y-%m-%d')
                        break
                    except ValueError:
                        print("Invalid date format. Please use YYYY-MM-DD.")
                        birthday = input("Enter your birthday (YYYY-MM-DD): ")
                else:
                    logger.error("Invalid birthday format entered")
                    print('Invalid date format!')
                    return False

            start_account = datetime.now().strftime('%Y-%m-%d')

            print("\nSelect membership type:")
            print("1. Gold (50% discount + free energy drink)")
            print("2. Silver (20% discount)")
            print("3. Bronze (No discount)")
            
            membership_choice = input("Enter your choice (1-3): ")
            membership = "gold" if membership_choice == "1" else "silver" if membership_choice == "2" else "bronze"

            print("\n*** Bank Account Information ***")
            bank_account = input("Enter your bank account number: ")
            while not bank_account:
                bank_account = input("Please enter your bank account number: ")
                
            bank_password = getpass.getpass("Enter your bank account password: ")
            while not bank_password:
                bank_password = getpass.getpass("Please enter your bank account password: ")
                
            initial_balance = input("Enter initial balance (default: 0.00): ")
            initial_balance = initial_balance if initial_balance else "0.00"
                
            bank = Bank(bank_account, Decimal(initial_balance), bank_password)
            bank_info = {
                "account": bank.account,
                "balance": str(bank.balance),
                "password": bank.password
            }

            counter = 0

            self.account_info.extend([
                username, hashed_password, user_uuid, final_phone,
                start_account, birthday, counter, bank_info, membership
            ])

            while True:
                confirm = input("Are you sure about the information? (Y/N): ").upper()
                if confirm == "Y":
                    self.accounts[username] = dict(zip(self.dictionary_keys, self.account_info))
                    success = self.user_manager.save_file(self.accounts)
                    if success:
                        logger.info(f"User account created successfully: {username}")
                        print(f"Account '{username}' created successfully!")
                    return success
                elif confirm == "N":
                    return self.create_account()
                else:
                    print("Please enter Y or N")
                    
        except Exception as e:
            logger.error(f"Error in create_account: {str(e)}")
            print("An error occurred during account creation. Please try again.")
            return False

    def edit_account(self):
        """Edit account information"""
        try:
            self.account_info = []
            
            new_username = input("Please enter your new username: ")
            logger.info(f"User {self.user_info['Username']} attempting to edit account to: {new_username}")
            
            while not new_username:
                new_username = input("Please enter a username: ")

            if new_username != self.user_info["Username"] and self.user_manager.login(new_username):
                logger.warning(f"Username already exists: {new_username}")
                print(f"User '{new_username}' already exists.")
                return False

            current_password = self.user_info["Password"]
            new_phone = input("Please enter new phone number: ")
            final_phone = new_phone if new_phone else self.user_info["Phone_num"]

            print("\n*** Update Bank Account Information ***")
            bank_account = input("Enter your new bank account number (press enter to keep current): ")
            if not bank_account:
                bank_account = self.user_info["Bank"]["account"]
                
            bank_password = getpass.getpass("Enter your new bank account password (press enter to keep current): ")
            if not bank_password:
                bank_password = self.user_info["Bank"]["password"]
                
            bank_balance = input("Enter new balance (press enter to keep current): ")
            if not bank_balance:
                bank_balance = self.user_info["Bank"]["balance"]

            bank_info = {
                "account": bank_account,
                "balance": bank_balance,
                "password": bank_password
            }

            start_account = self.user_info["start_account"]
            birthday = self.user_info["birth_day"]
            counter = self.user_info["counter"]
            membership = self.user_info["membership"]
            user_uuid = self.user_info["UUID"]
            
            self.account_info.extend([
                new_username, current_password, user_uuid, final_phone,
                start_account, birthday, counter, bank_info, membership
            ])
            
            self.accounts[new_username] = dict(zip(self.dictionary_keys, self.account_info))


            print(f"\nOld information: {self.user_info}")
            print(f"New information: {self.accounts[new_username]}")


            while True:
                confirm = input("Are you sure about these changes? (Y/N): ").upper()
                if confirm == "Y":
                    success = self.user_manager.edit_account(self.user_info["Username"], new_username, self.accounts)
                    if success:
                        logger.info(f"User account updated successfully: {new_username}")
                        self.user_info = self.accounts[new_username]
                        print("Account updated successfully!")
                    return success
                elif confirm == "N":
                    return self.edit_account()
                else:
                    print("Please enter Y or N")
                    
        except Exception as e:
            logger.error(f"Error in edit_account: {str(e)}")
            print("An error occurred during account editing. Please try again.")
            return False

    def change_password(self):
        """Change user password"""
        try:
            self.account_info = []
            username = self.user_info["Username"]
            logger.info(f"User {username} attempting to change password")
            
            old_password = getpass.getpass("Please enter your current password: ").encode()
            hash_pass = hashlib.sha256()
            hash_pass.update(old_password)
            hashed_old_password = hash_pass.hexdigest()

            if hashed_old_password != self.user_info["Password"]:
                logger.warning(f"Invalid old password attempt for user: {username}")
                print("Your current password is incorrect.")
                return self.change_password()

            new_password = getpass.getpass("Please enter your new password: ").encode()
            hash_new_pass = hashlib.sha256()
            hash_new_pass.update(new_password)
            hashed_new_password = hash_new_pass.hexdigest()

            confirm_password = getpass.getpass("Please confirm your new password: ").encode()
            hash_confirm_pass = hashlib.sha256()
            hash_confirm_pass.update(confirm_password)
            hashed_confirm_password = hash_confirm_pass.hexdigest()

            if hashed_new_password != hashed_confirm_password:
                logger.warning(f"Password mismatch during change for user: {username}")
                print("Your new password and confirmation do not match!")
                return self.change_password()
            

            self.account_info.extend([
                username, hashed_new_password, self.user_info["UUID"], self.user_info["Phone_num"],
                self.user_info["start_account"], self.user_info["birth_day"],
                self.user_info["counter"], self.user_info["Bank"], self.user_info["membership"]
            ])
            
            self.accounts[username] = dict(zip(self.dictionary_keys, self.account_info))
            
            print(f"\nPassword changed successfully for user: {username}")

            success = self.user_manager.change_password(username, self.accounts)
            if success:
                logger.info(f"Password changed successfully for user: {username}")
                self.user_info = self.accounts[username]
                
            return success
            
        except Exception as e:
            logger.error(f"Error in change_password: {str(e)}")
            print("An error occurred during password change. Please try again.")
            return False

    def login(self):
        """User login"""
        try:
            username = input("Enter username: ")
            logger.info(f"Login attempt for username: {username}")
            
            while not username:
                username = input("Please enter a username: ")

            password = getpass.getpass("Enter password: ").encode()
            
            while not password:
                password = getpass.getpass("Please enter a password: ").encode()


            hash_pass = hashlib.sha256()
            hash_pass.update(password)
            hashed_password = hash_pass.hexdigest()
            
            user_data = self.user_manager.login(username)
            
            if not user_data:
                logger.warning(f"Login failed - user not found: {username}")
                print("Account does not exist")
                return False

            if user_data["Password"] == hashed_password:
                logger.info(f"Login successful for user: {username}")
                print("Login successful!")
                self.user_info = user_data
                self.logged_in = True
                return True
            else:
                logger.warning(f"Login failed - incorrect password for user: {username}")
                print("Password is incorrect")
                return self.login()
                
        except Exception as e:
            logger.error(f"Error in login: {str(e)}")
            print("An error occurred during login. Please try again.")
            return False

    def cinema_reservation(self):
        """Make a cinema reservation with birthday discount feature"""
        try:
            print("\n*** Cinema Reservation System ***")
            self.cinema.show_movies()
            
            movie_id = input("\nEnter movie ID: ")
            show_time = input("Enter show time: ")
            tickets_count = int(input("Enter number of tickets: "))
            
            logger.info(f"User {self.user_info['Username']} attempting to reserve {tickets_count} tickets for movie {movie_id} at {show_time}")
            
            success, message = self.cinema.make_reservation(
                self.user_info["Username"], self.user_info, movie_id, show_time, tickets_count
            )
            
            print(message)
            
            if success:
                bank_info = self.user_info["Bank"]
                
                
                reservation_price = Decimal(message.split("$")[-1])
                
                
                try:
                    today = datetime.now().date()
                    user_birthday = datetime.strptime(self.user_info["birth_day"], "%Y-%m-%d").date()
                    
                    
                    if today.month == user_birthday.month and today.day == user_birthday.day:
    
                        original_price = reservation_price
                        reservation_price = reservation_price / 2
                        

                        assert reservation_price == original_price / 2, "Birthday discount calculation error"
                        
                        print("Happy birthday! 50% discount applied for your reservation!")
                        logger.info(f"Birthday discount applied for user {self.user_info['Username']}. Original price: {original_price}, Discounted price: {reservation_price}")
                except Exception as e:
                    logger.error(f"Error applying birthday discount: {str(e)}")
                    
                
                
                bank_password = getpass.getpass("Enter your bank password to complete payment: ")
                
                bank = Bank(bank_info["account"], Decimal(bank_info["balance"]), bank_info["password"])
                
                if bank.withdraw(reservation_price, bank_password):
                    logger.info(f"Payment successful for reservation: {message}")
                    print("Payment successful!")
                    bank_info["balance"] = str(bank.balance)
                    self.user_info["Bank"] = bank_info
                    self.accounts[self.user_info["Username"]] = self.user_info
                    self.user_manager.change_password(self.user_info["Username"], self.accounts)
                else:
                    logger.warning(f"Payment failed for reservation: {message}")
                    print("Payment failed!")
                    
        except Exception as e:
            logger.error(f"Error in cinema_reservation: {str(e)}")
            print("An error occurred during cinema reservation. Please try again.")

    def view_reservations(self):
        """View user reservations"""
        try:
            logger.info(f"User {self.user_info['Username']} viewing reservations")
            self.cinema.show_user_reservations(self.user_info["Username"])
        except Exception as e:
            logger.error(f"Error in view_reservations: {str(e)}")
            print("An error occurred while viewing reservations. Please try again.")

    def upgrade_membership(self):
        """Upgrade user membership"""
        try:
            print("\nCurrent membership:", self.user_info.get("membership", "bronze"))
            print("\nUpgrade membership:")
            print("1. Gold (50% discount + free energy drink) - $50")
            print("2. Silver (20% discount) - $20")
            print("3. Cancel")
            
            choice = input("Enter your choice (1-3): ")
            
            if choice == "1":
                new_membership = "gold"
                cost = Decimal('50.0')
            elif choice == "2":
                new_membership = "silver"
                cost = Decimal('20.0')
            else:
                return
            
            logger.info(f"User {self.user_info['Username']} attempting to upgrade membership to {new_membership}")
            
            bank_info = self.user_info["Bank"]
            
            bank_password = getpass.getpass("Enter your bank password to complete payment: ")
            
            bank = Bank(bank_info["account"], Decimal(bank_info["balance"]), bank_info["password"])
            
            if bank.withdraw(cost, bank_password):
                self.user_info["membership"] = new_membership
                bank_info["balance"] = str(bank.balance)
                self.user_info["Bank"] = bank_info
                self.accounts[self.user_info["Username"]] = self.user_info
                self.user_manager.change_password(self.user_info["Username"], self.accounts)
                logger.info(f"Membership upgraded successfully to {new_membership} for user: {self.user_info['Username']}")
                print(f"Membership upgraded to {new_membership} successfully!")
            else:
                logger.warning(f"Membership upgrade failed for user: {self.user_info['Username']}")
                print("Payment failed! Membership upgrade canceled.")
                
        except Exception as e:
            logger.error(f"Error in upgrade_membership: {str(e)}")
            print("An error occurred during membership upgrade. Please try again.")

    def deposit_to_bank(self):
        """Deposit money to bank account"""
        try:
            bank_info = self.user_info["Bank"]
            
            amount = input("Enter amount to deposit: ")
            if not amount or Decimal(amount) <= 0:
                print("Invalid amount!")
                return
                
            logger.info(f"User {self.user_info['Username']} attempting to deposit ${amount}")
            
            bank_password = getpass.getpass("Enter your bank password: ")
            
            bank = Bank(bank_info["account"], Decimal(bank_info["balance"]), bank_info["password"])
            
            if bank.deposit(Decimal(amount), bank_password):
                print("Deposit successful!")
                bank_info["balance"] = str(bank.balance)
                self.user_info["Bank"] = bank_info
                self.accounts[self.user_info["Username"]] = self.user_info
                self.user_manager.change_password(self.user_info["Username"], self.accounts)
                logger.info(f"Deposit successful for user: {self.user_info['Username']}")
            else:
                logger.warning(f"Deposit failed for user: {self.user_info['Username']}")
                print("Deposit failed!")
                
        except Exception as e:
            logger.error(f"Error in deposit_to_bank: {str(e)}")
            print("An error occurred during deposit. Please try again.")

    def check_balance(self):
        """Check bank account balance"""
        try:
            bank_info = self.user_info["Bank"]
            logger.info(f"User {self.user_info['Username']} checked balance")
            print(f"Your current balance: ${bank_info['balance']}")
        except Exception as e:
            logger.error(f"Error in check_balance: {str(e)}")
            print("An error occurred while checking balance. Please try again.")

    def show_info(self):
        """Show user information"""
        try:
            print("\n" + "="*40)
            print("          USER INFORMATION")
            print("="*40)
            for key, value in self.user_info.items():
                if key != "Password":  
                    if key == "Bank":
                        print(f"{key}: Account: {value['account']}, Balance: ${value['balance']}")
                    else:
                        print(f"{key}: {value}")
            print("="*40)
            logger.info(f"User {self.user_info['Username']} viewed their information")
        except Exception as e:
            logger.error(f"Error in show_info: {str(e)}")
            print("An error occurred while showing information. Please try again.")

    def main_menu_handler(self, option):
        """Handle main menu options"""
        try:
            if option == "1":
                return self.create_account()
            elif option == "2":
                return self.login()
            elif option == "0":
                logger.info("Application exited by user")
                print("Goodbye!")
                return sys.exit()
            else:
                logger.warning(f"Invalid menu option selected: {option}")
                print("Invalid option!")
                return False
        except Exception as e:
            logger.error(f"Error in main_menu_handler: {str(e)}")
            print("An error occurred. Please try again.")
            
    def dashboard_handler(self, option):
        """Handle dashboard options"""
        try:
            if option == "1":
                return self.show_info()
            elif option == "2":
                return self.edit_account()
            elif option == "3":
                return self.change_password()
            elif option == "4":
                return self.cinema_reservation()
            elif option == "5":
                return self.view_reservations()
            elif option == "6":
                return self.upgrade_membership()
            elif option == "7":
                return self.deposit_to_bank()
            elif option == "8":
                return self.check_balance()
            elif option == "0":
                logger.info(f"User {self.user_info['Username']} logged out")
                self.logged_in = False
                self.user_info = None
                print("Logged out successfully!")
                return True
            else:
                logger.warning(f"Invalid dashboard option selected: {option}")
                print("Invalid option!")
                return False
        except Exception as e:
            logger.error(f"Error in dashboard_handler: {str(e)}")
            print("An error occurred. Please try again.")
                    
if __name__ == "__main__":
    """Main application entry point"""
    try:
        application = Main()
        
        while True:
            if not application.logged_in:
                application.display_menu()
                choice = input("Please select an option: ")
                application.main_menu_handler(choice)
            else:
                application.account_menu()
                option = input("Please select an option: ")
                application.dashboard_handler(option)
                
    except Exception as e:
        logger.critical(f"Critical error in main application: {str(e)}")
        print("A critical error occurred. Application will exit.")