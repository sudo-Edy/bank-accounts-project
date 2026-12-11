import csv

from PyQt6.QtWidgets import *
from gui import *
from accounts import *
from storage import *


# note to self: gui first (designer -> pyuic6 -> gui.py), then this
# QMainWindow = actual window, Ui_MainWindow = my layout
# names must match designer or it breaks
class Logic(QMainWindow, Ui_MainWindow):  # AI suggestion/help - built on my lab code
    """Connects the bank window to the accounts and the csv file"""

    FIRST_ID = 1001
    MAX_AMOUNT = 1000000

    def __init__(self)-> None:
        """Method to set up the window, load the saved accounts, and connect the buttons"""
        super().__init__()
        self.setupUi(self)
        self.__accounts = {}

        # note to self: clicked/connect come from pyqt, lambda so it only runs on click
        self.button_create.clicked.connect(lambda: self.create_account())
        self.button_deposit.clicked.connect(lambda: self.deposit())
        self.button_withdraw.clicked.connect(lambda: self.withdraw())
        self.button_delete.clicked.connect(lambda: self.delete_account())
        self.combo_accounts.currentIndexChanged.connect(lambda: self.update_display())

        self.load_accounts()
        self.update_display()

    def load_accounts(self)-> None:  # AI suggestion/help - each row gets its own try so one bad row is skipped, not a crash
        """Method to rebuild the accounts from the csv file, skipping any bad rows"""
        try:
            rows = read_accounts()
        except (OSError, csv.Error):
            self.label_message.setText("Could not read accounts.csv")
            return

        skipped = 0
        for row in rows:
            try:
                account_id, name, account_type, balance = row
                if account_type == "Saving":
                    account = SavingAccount(int(account_id), name)
                else:
                    account = Account(int(account_id), name)
                account.set_balance(float(balance))
            except ValueError:
                skipped += 1
                continue
            self.__accounts[account.get_id()] = account
            self.combo_accounts.addItem(f"{account.get_id()} - {name}", account.get_id())

        if skipped:
            self.label_message.setText(f"Skipped {skipped} bad row(s) in accounts.csv")

    def save_accounts(self)-> None:
        """Method to write every account to the csv file, or show a message if it can't"""
        rows = []
        for account in self.__accounts.values():
            account_type = "Saving" if isinstance(account, SavingAccount) else "Checking"
            rows.append([account.get_id(), account.get_name(), account_type, f"{account.get_balance():.2f}"])
        try:
            write_accounts(rows)
        except OSError:
            self.label_message.setText("Could not save - close accounts.csv and try again")

    def add_history(self, text: str)-> None:
        """Method to add a line to the top of the history list"""
        self.list_history.insertItem(0, text)

    def create_account(self)-> None:
        """Method to create an account from the name box and the picked type, with its own ID"""
        name = self.input_name.text().strip()
        if name == "":
            self.label_message.setText("Enter an account name")
            return

        account_id = max(self.__accounts, default=Logic.FIRST_ID - 1) + 1  # AI suggestion/help - biggest ID + 1 (1001 if none) so it never clashes with an existing account
        if self.radio_checking.isChecked():
            account = Account(account_id, name)
        elif self.radio_saving.isChecked():
            account = SavingAccount(account_id, name)
        else:
            self.label_message.setText("Pick Checking or Saving")
            return

        self.__accounts[account_id] = account
        self.combo_accounts.addItem(f"{account_id} - {name}", account_id)
        self.combo_accounts.setCurrentIndex(self.combo_accounts.count() - 1)
        self.input_name.clear()
        self.label_message.setText(f"Created account {account_id} for {name}")
        self.add_history(f"Created {account_id} - {name}")
        self.save_accounts()

    def get_amount(self)-> float | None:  # AI suggestion/help - one place checks every amount so deposit and withdraw don't repeat it
        """Method to read the amount box, rounded to cents
        returns the amount, or None if it is not a number, not more than 0, or over MAX_AMOUNT"""
        try:
            amount = round(float(self.input_amount.text().strip()), 2)
        except ValueError:
            amount = 0

        if not amount > 0:  # AI suggestion/help - written this way so "nan" gets rejected too
            self.label_message.setText("Enter an amount greater than 0")
            return None
        if amount > Logic.MAX_AMOUNT:
            self.label_message.setText(f"Enter an amount up to ${Logic.MAX_AMOUNT:,.2f}")
            return None
        return amount

    def get_selected_account(self)-> Account | None:
        """Method to get the account picked in the drop-down
        returns the picked account, or None if there are no accounts"""
        return self.__accounts.get(self.combo_accounts.currentData())

    def deposit(self)-> None:
        """Method to deposit the typed amount into the picked account"""
        account = self.get_selected_account()
        if account is None:
            self.label_message.setText("Create an account first")
            return
        amount = self.get_amount()
        if amount is None:
            return

        account.deposit(amount)
        self.finish_change(f"Deposited ${amount:.2f} to {account.get_id()}")

    def withdraw(self)-> None:
        """Method to withdraw the typed amount from the picked account"""
        account = self.get_selected_account()
        if account is None:
            self.label_message.setText("Create an account first")
            return
        amount = self.get_amount()
        if amount is None:
            return

        if not account.withdraw(amount):
            if isinstance(account, SavingAccount):
                self.label_message.setText(f"Saving must keep ${SavingAccount.MINIMUM:.2f}")
            else:
                self.label_message.setText("Not enough money in this account")
            return
        self.finish_change(f"Withdrew ${amount:.2f} from {account.get_id()}")

    def delete_account(self)-> None:
        """Method to delete the picked account, take it out of the drop-down, and save"""
        account = self.get_selected_account()
        if account is None:
            self.label_message.setText("Create an account first")
            return

        del self.__accounts[account.get_id()]
        self.combo_accounts.removeItem(self.combo_accounts.currentIndex())
        text = f"Deleted {account.get_id()} - {account.get_name()}"
        self.label_message.setText(text)
        self.add_history(text)
        self.save_accounts()
        self.update_display()

    def finish_change(self, text: str)-> None:
        """Method to show the new balance, log the change in history, and save"""
        self.update_display()
        self.input_amount.clear()
        self.label_message.setText(text)
        self.add_history(text)
        self.save_accounts()

    def update_display(self)-> None:
        """Method to show the picked account's ID and balance"""
        account = self.get_selected_account()
        if account is None:
            self.label_id.setText("-")
            self.label_balance.setText("$0.00")
        else:
            self.label_id.setText(str(account.get_id()))
            self.label_balance.setText(f"${account.get_balance():.2f}")
