import os
import json

class UserManagement:
    def __init__(self, file_path="database.json"):
        self.file = file_path
        
    def save_file(self, account):
        if os.path.exists(self.file):
            with open(self.file, "r") as file:
                try:
                    old_data = json.load(file)
                except json.JSONDecodeError:
                    old_data = {}
        else:
            old_data = {}
                        
        username = list(account.keys())[0]


        if username in old_data:
            print(f"User '{username}' already exists.")
            return False

        old_data.update(account)

        with open(self.file, "w") as file:
            json.dump(old_data, file, indent=2)
            print(f"User '{username}' has been registered successfully.")
            return True

    def edit_account(self, old_username, new_username, account_data):
        if os.path.exists(self.file):
            with open(self.file, "r") as file:
                try:
                    old_data = json.load(file)
                except json.JSONDecodeError:
                    old_data = {}
        else:
            old_data = {}


        if old_username in old_data:
            del old_data[old_username]


        old_data.update(account_data)

        with open(self.file, "w") as file:
            json.dump(old_data, file, indent=2)
            print(f"User information for '{new_username}' has been updated.")
            return True

    def change_password(self, username, account_data):
        if os.path.exists(self.file):
            with open(self.file, "r") as file:
                try:
                    old_data = json.load(file)
                except json.JSONDecodeError:
                    old_data = {}
        else:
            old_data = {}


        if username in old_data:
            del old_data[username]


        old_data.update(account_data)

        with open(self.file, "w") as file:
            json.dump(old_data, file, indent=2)
            print(f"Password for '{username}' has been changed successfully.")
            return True

    def login(self, username):
        if os.path.exists(self.file):
            with open(self.file, "r") as file:
                try:
                    data = json.load(file)
                except json.JSONDecodeError:
                    data = {}
        else:
            data = {}
            
        return data.get(username, False)
    
    def load_user_info(self, username):
        if os.path.exists(self.file):
            with open(self.file, "r") as file:
                try:
                    data = json.load(file)
                except json.JSONDecodeError:
                    data = {}
        else:
            data = {}
            
        return data.get(username, False)