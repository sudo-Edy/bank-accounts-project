class Account:
    """A bank account with an ID, a name, and a balance that can't go below 0"""

    def __init__(self, account_id: int, name: str, balance: float = 0)-> None:
        """Method to set up a new account with its ID, name, and starting balance (0 if not given)"""
        # note to self: encapsulation, __ makes these private so only the get/set methods touch them
        self.__account_id = account_id
        self.__account_name = name
        self.__account_balance = 0
        self.set_balance(balance)

    def deposit(self, amount: float)-> bool:
        """Method to add money to the account
        returns True if deposited, False if the amount is 0 or less"""
        if amount <= 0:
            return False
        self.__account_balance = round(self.__account_balance + amount, 2)
        return True

    def withdraw(self, amount: float)-> bool:
        """Method to take money out of the account
        returns True if withdrawn, False if the amount is 0 or less or more than the balance"""
        if amount <= 0 or amount > self.__account_balance:
            return False
        self.__account_balance = round(self.__account_balance - amount, 2)
        return True

    def get_balance(self)-> float:
        """Method to get the balance, returns the account balance"""
        return self.__account_balance

    def get_id(self)-> int:
        """Method to get the account ID, returns the ID number"""
        return self.__account_id

    def get_name(self)-> str:
        """Method to get the account name, returns the name"""
        return self.__account_name

    def set_balance(self, value: float)-> None:
        """Method to set the balance rounded to cents (a negative value becomes 0)"""
        if value < 0:
            value = 0
        self.__account_balance = round(value, 2)

    def __str__(self)-> str:
        """Method to show the account details, returns the ID, name, and balance"""
        return f"Account ID = {self.get_id()}, Account name = {self.get_name()}, Account balance = {self.get_balance():.2f}"


class SavingAccount(Account):
    """An account that always keeps at least $100"""

    MINIMUM = 100

    def __init__(self, account_id: int, name: str)-> None:
        """Method to set up a new saving account that starts at the minimum"""
        super().__init__(account_id, name, SavingAccount.MINIMUM)

    def withdraw(self, amount: float)-> bool:
        """Method to take money out without going below MINIMUM
        returns True if withdrawn, False if not valid or it would go below MINIMUM"""
        if round(self.get_balance() - amount, 2) < SavingAccount.MINIMUM:
            return False
        # use the normal Account withdraw
        return super().withdraw(amount)

    def set_balance(self, value: float)-> None:
        """Method to set the balance (a value below MINIMUM becomes MINIMUM)"""
        if value < SavingAccount.MINIMUM:
            value = SavingAccount.MINIMUM
        super().set_balance(value)

    def __str__(self)-> str:
        """Method to show the saving account details, returns the type, ID, name, and balance"""
        return "SAVING ACCOUNT: " + super().__str__()
