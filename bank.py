from decimal import Decimal

class Bank:
    def __init__(self, account: str, balance: Decimal, password: str):
        self.account = account
        self.password = password
        self.balance = balance

    def deposit(self, amount: Decimal, password: str):
        if password != self.password:
            print('Sorry, that\'s the wrong password!')
            return False

        if amount < Decimal('0.00'):
            print('You can\'t deposit a negative amount!')
            return False
        
        self.balance += amount
        return True

    def withdraw(self, amount: Decimal, password: str):
        if password != self.password:
            print('Sorry, that\'s the wrong password!')
            return False

        if amount > self.balance:
            print('You don\'t have enough balance!')
            return False
           
        if amount <= Decimal('0.00'):
            print('You can\'t withdraw a negative or zero amount!')
            return False
        
        self.balance -= amount
        return True
        
    def get_balance(self, password: str):
        if password != self.password:
            print('Sorry, that\'s the wrong password!')
            return None
            
        return self.balance