from datetime import datetime
from typing import List, Dict
from decimal import Decimal

class User:
    def __init__(self, user_id: str, name: str, email: str):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.groups = [] 
        self.balances = {} 

class Group:
    def __init__(self, group_id: str, name: str, created_by: User):
        self.group_id = group_id
        self.name = name
        self.members: List[User] = [created_by]
        self.expenses: List[Expense] = []
        self.created_by = created_by
        self.created_at = datetime.now()

class Expense:
    def __init__(self, expense_id: str, description: str, amount: Decimal, 
                 paid_by: User, group: Group, expense_type: str = "EQUAL"):
        self.expense_id = expense_id
        self.description = description
        self.amount = amount
        self.paid_by = paid_by
        self.group = group
        self.expense_type = expense_type  # EQUAL, PERCENTAGE and EXACT
        self.shares: Dict[User, Decimal] = {}
        self.created_at = datetime.now() 