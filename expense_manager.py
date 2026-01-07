from typing import List, Dict
from decimal import Decimal
from models import User, Group, Expense 
from database import DatabaseManager
import uuid
import json
from datetime import datetime

class ExpenseManager:
    def __init__(self):
        self.db = DatabaseManager()
        self.users = {} 
        self.groups = {}  
        self.expenses = {}
        self.load_data()  # load initial data from db


    def load_data(self):
        # load all users
        cursor = self.db.conn.cursor()
        cursor.execute('SELECT * FROM users')
        for row in cursor.fetchall():

            user = User(row[0], row[1], row[2])
            self.users[user.user_id] = user

        # Load all groups and their members
        cursor.execute('SELECT * FROM groups')
        for row in cursor.fetchall():
            group = Group(row[0], row[1], self.users[row[2]])
            self.groups[group.group_id] = group
            
        # load grp memberships
        cursor.execute('SELECT group_id, user_id FROM group_members')
        for row in cursor.fetchall():
            group_id, user_id = row[0], row[1]
            if group_id in self.groups and user_id in self.users:
                group = self.groups[group_id]
                user = self.users[user_id]
                
                # add user to grp members if not already there
                if user not in group.members:
                    group.members.append(user)
                

                # add grp to user's groups if not already there
                if group not in user.groups:
                    user.groups.append(group)
            

        # load all expenses and update balances
        cursor.execute('SELECT * FROM expenses')
        for row in cursor.fetchall():
            group = self.groups[row[1]]

            paid_by = self.users[row[4]]
            expense = Expense(
                row[0], row[2], Decimal(row[3]),
                paid_by, group, row[5]
            )
            expense.created_at = datetime.strptime(row[6], '%Y-%m-%d %H:%M:%S.%f')
            expense.shares = {
                self.users[user_id]: Decimal(amount)
                for user_id, amount in json.loads(row[7]).items()
            }
            self.expenses[expense.expense_id] = expense
            group.expenses.append(expense)
            self._update_balances(expense)

    def create_user(self, name: str, email: str, password: str) -> User:
        # check if user with email already exists
        existing_user = self.get_user_by_email(email, password)
        if existing_user:


            return None
        
        user_id = str(uuid.uuid4())
        if self.db.create_user(user_id, name, email, password):
            user = User(user_id, name, email)
            self.users[user_id] = user
            return user
        return None

    def get_user_by_email(self, email: str, password: str) -> User:
        user_data = self.db.get_user_by_email(email, password)
        if user_data:
            if user_data['user_id'] not in self.users:

                user = User(user_data['user_id'], user_data['name'], user_data['email'])
                self.users[user_data['user_id']] = user
            return self.users[user_data['user_id']]
        return None

    def create_group(self, name: str, created_by: User) -> Group:
        group_id = str(uuid.uuid4())
        if self.db.create_group(group_id, name, created_by.user_id):
            group = Group(group_id, name, created_by)
            self.groups[group_id] = group
            created_by.groups.append(group)
            return group
        return None

    def add_user_to_group(self, user: User, group: Group) -> bool:
        if self.db.add_group_member(group.group_id, user.user_id):
            # add grp to user's groups list if not already there
            if group not in user.groups:
                user.groups.append(group)
            

            # add user to grp members list if not already there    
            if user not in group.members:
                group.members.append(user)
            

            self.refresh_group(group)  # refresh grp data after adding member
            return True
        return False

    def add_expense(self, description: str, amount: Decimal, paid_by: User,
                   group: Group, expense_type: str = "EQUAL",
                   shares: dict = None) -> Expense:
        expense_id = str(uuid.uuid4())
        
        # cal shares if not provided (EQUAL split)
        if expense_type == "EQUAL":
            share_amount = amount / len(group.members)
            shares = {member: share_amount for member in group.members}
        elif shares is None:

            # if shares is None for non-EQUAL split, return None
            return None
        

        # validate total shares equals total amount
        total_shares = sum(shares.values())
        if total_shares != amount:

            return None

        # convert shares dict to use user_ids for db storage
        shares_data = {user.user_id: str(share_amount) for user, share_amount in shares.items()}
        

        if self.db.create_expense(
            expense_id, group.group_id, description, amount,
            paid_by.user_id, expense_type, shares_data
        ):
            # create expense object
            expense = Expense(
                expense_id, description, amount,
                paid_by, group, expense_type
            )

            expense.shares = shares  # use the original shares with User objects
            

            # add to grp and update balances
            group.expenses.append(expense)
            self._update_balances(expense)
            self.expenses[expense_id] = expense
            

            # refresh grp data to ensure consistency
            self.refresh_group(group)
            return expense

        return None

    def _update_balances(self, expense: Expense) -> None:
        for user, share in expense.shares.items():
            if user != expense.paid_by:
                if user not in expense.paid_by.balances:
                    expense.paid_by.balances[user] = Decimal('0')
                expense.paid_by.balances[user] += share
                
                if expense.paid_by not in user.balances:
                    user.balances[expense.paid_by] = Decimal('0')
                user.balances[expense.paid_by] -= share

    def get_user_balance(self, user: User) -> Dict[User, Decimal]:
        return user.balances

    def get_group_expenses(self, group: Group) -> List[Expense]:
        return group.expenses

    def add_settlement(self, payer: User, receiver: User, amount: Decimal) -> bool:
        # update balances
        if payer not in receiver.balances:
            receiver.balances[payer] = Decimal('0')
        receiver.balances[payer] -= amount

        
        if receiver not in payer.balances:
            payer.balances[receiver] = Decimal('0')
        payer.balances[receiver] += amount
        
        return True 

    def delete_expense(self, group: Group, expense: Expense) -> bool:
        if self.db.delete_expense(expense.expense_id):
            if expense.expense_id in self.expenses:
                del self.expenses[expense.expense_id]
            self.refresh_group(group)  # refresh grp data after deleting expense
            return True
        return False 


    def refresh_group(self, group: Group):
        # clear existing data
        group.members.clear()
        group.expenses.clear()
        

        # reload members
        members = self.db.get_group_members(group.group_id)
        for member_data in members:

            member = self.users[member_data['user_id']]
            group.members.append(member)

        # reload expenses
        expenses = self.db.get_group_expenses(group.group_id)
        for expense_data in expenses:

            paid_by = self.users[expense_data['paid_by']]
            expense = Expense(
                expense_data['expense_id'],
                expense_data['description'],
                expense_data['amount'],
                paid_by,
                group,
                expense_data['expense_type']
            )
            expense.created_at = expense_data['created_at']
            
            # convert shares from user_ids back to User objects
            shares = {}
            for user_id, amount in expense_data['shares'].items():
                if user_id in self.users:

                    shares[self.users[user_id]] = Decimal(amount)
            expense.shares = shares
            
            self.expenses[expense.expense_id] = expense
            group.expenses.append(expense)

        # recal all balances for grp members
        self.recalculate_balances(group)


    def recalculate_balances(self, group: Group):
        # clear existing balances
        for member in group.members:
            member.balances.clear()
            

        # recal all balances from expenses
        for expense in group.expenses:
            self._update_balances(expense) 