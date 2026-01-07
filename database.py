import sqlite3
from decimal import Decimal
from datetime import datetime
import json
import logging
from typing import Optional, Dict
from receipt_models.receipt import Receipt 

class DatabaseManager:
    def __init__(self):
        self.conn = sqlite3.connect('expenses.db')
        self.create_tables()
        self.fix_datetime_formats()  # fix the datetime formats
        

    def create_tables(self):
        cursor = self.conn.cursor()
        
        # users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,

                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        ''')
        

        # gep table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                group_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                created_by TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL,
                FOREIGN KEY (created_by) REFERENCES users (user_id)
            )
        ''')
        
        # grp members table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS group_members (
                group_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                joined_at TIMESTAMP NOT NULL,
                FOREIGN KEY (group_id) REFERENCES groups (group_id),
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                PRIMARY KEY (group_id, user_id)
            )
        ''')
        
        # expenses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                expense_id TEXT PRIMARY KEY,

                group_id TEXT NOT NULL,
                description TEXT NOT NULL,
                amount DECIMAL NOT NULL,
                paid_by TEXT NOT NULL,
                expense_type TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL,
                shares TEXT NOT NULL,
                FOREIGN KEY (group_id) REFERENCES groups (group_id),
                FOREIGN KEY (paid_by) REFERENCES users (user_id)
            )
        ''')
        
        # receipts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS receipts (
                receipt_id TEXT PRIMARY KEY,
                expense_id TEXT,
                merchant_name TEXT NOT NULL,
                transaction_date TIMESTAMP NOT NULL,
                total DECIMAL NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_by TEXT NOT NULL,
                subtotal DECIMAL NOT NULL,
                tax DECIMAL NOT NULL,
                FOREIGN KEY (expense_id) REFERENCES expenses (expense_id),
                FOREIGN KEY (uploaded_by) REFERENCES users (user_id)
            )
        ''')
        
        # receipt items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS receipt_items (
                item_id TEXT PRIMARY KEY,
                receipt_id TEXT NOT NULL,
                description TEXT NOT NULL,
                amount DECIMAL NOT NULL,
                quantity INTEGER NOT NULL,
                assigned_to TEXT,
                FOREIGN KEY (receipt_id) REFERENCES receipts (receipt_id),
                FOREIGN KEY (assigned_to) REFERENCES group_members (user_id)
            )
        ''')
        
        self.conn.commit()

    # user operations
    def create_user(self, user_id: str, name: str, email: str, password: str) -> bool:
        try:
            cursor = self.conn.cursor()

            cursor.execute('''
                INSERT INTO users (user_id, name, email, password)
                VALUES (?, ?, ?, ?)
            ''', (user_id, name, email, password))
            self.conn.commit()
            return True

        except sqlite3.IntegrityError:
            return False

    def get_user(self, user_id: str) -> dict:
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        if row:
            return {
                'user_id': row[0],
                'name': row[1],
                'email': row[2]
            }
        return None

    def get_user_by_email(self, email: str, password: str) -> dict:
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ? AND password = ?', (email, password))
        row = cursor.fetchone()
        if row:
            return {
                'user_id': row[0],
                'name': row[1],
                'email': row[2]
            }
        return None

    # grp operations
    def create_group(self, group_id: str, name: str, created_by: str) -> bool:
        try:
            cursor = self.conn.cursor()
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
            cursor.execute('''
                INSERT INTO groups (group_id, name, created_by, created_at)
                VALUES (?, ?, ?, ?)
            ''', (group_id, name, created_by, now))
            
            # add creator as first member
            cursor.execute('''
                INSERT INTO group_members (group_id, user_id, joined_at)
                VALUES (?, ?, ?)
            ''', (group_id, created_by, now))

            
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_group(self, group_id: str) -> dict:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT g.*, u.name as creator_name 
            FROM groups g
            JOIN users u ON g.created_by = u.user_id
            WHERE g.group_id = ?
        ''', (group_id,))
        row = cursor.fetchone()
        if row:
            return {
                'group_id': row[0],
                'name': row[1],
                'created_by': row[2],
                'created_at': datetime.strptime(row[3], '%Y-%m-%d %H:%M:%S.%f'),
                'creator_name': row[4]
            }
        return None

    def get_user_groups(self, user_id: str) -> list:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT g.* FROM groups g
            JOIN group_members gm ON g.group_id = gm.group_id
            WHERE gm.user_id = ?
        ''', (user_id,))
        return [{
            'group_id': row[0],
            'name': row[1],
            'created_by': row[2],
            'created_at': datetime.strptime(row[3], '%Y-%m-%d %H:%M:%S.%f')
        } for row in cursor.fetchall()]

    def add_group_member(self, group_id: str, user_id: str) -> bool:
        try:
            cursor = self.conn.cursor()
            joined_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
            cursor.execute('''
                INSERT INTO group_members (group_id, user_id, joined_at)
                VALUES (?, ?, ?)
            ''', (group_id, user_id, joined_at))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_group_members(self, group_id: str) -> list:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT u.user_id, u.name, u.email, gm.joined_at 
            FROM users u
            JOIN group_members gm ON u.user_id = gm.user_id
            WHERE gm.group_id = ?
        ''', (group_id,))
        
        members = []
        for row in cursor.fetchall():
            try:
                joined_at = datetime.strptime(row[3], '%Y-%m-%d %H:%M:%S.%f')
            except ValueError:
                joined_at = datetime.now()
            

            members.append({
                'user_id': row[0],
                'name': row[1],
                'email': row[2],
                'joined_at': joined_at
            })
        return members

    # expense operations
    def create_expense(self, expense_id: str, group_id: str, description: str,
                      amount: Decimal, paid_by: str, expense_type: str,
                      shares: dict) -> bool:

        try:
            cursor = self.conn.cursor()
            created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
            cursor.execute('''
                INSERT INTO expenses (
                    expense_id, group_id, description, amount,
                    paid_by, expense_type, created_at, shares
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                expense_id, group_id, description, str(amount),
                paid_by, expense_type, created_at,
                json.dumps(shares)
            ))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_group_expenses(self, group_id: str) -> list:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT e.*, u.name as paid_by_name
            FROM expenses e
            JOIN users u ON e.paid_by = u.user_id
            WHERE e.group_id = ?
            ORDER BY e.created_at DESC
        ''', (group_id,))
        return [{
            'expense_id': row[0],
            'group_id': row[1],
            'description': row[2],
            'amount': Decimal(row[3]),
            'paid_by': row[4],
            'paid_by_name': row[8],
            'expense_type': row[5],
            'created_at': datetime.strptime(row[6], '%Y-%m-%d %H:%M:%S.%f'),
            'shares': json.loads(row[7])
        } for row in cursor.fetchall()]

    def get_user_expenses(self, user_id: str) -> list:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT e.*, g.name as group_name
            FROM expenses e
            JOIN groups g ON e.group_id = g.group_id
            JOIN group_members gm ON g.group_id = gm.group_id
            WHERE gm.user_id = ?
            ORDER BY e.created_at DESC
        ''', (user_id,))
        return [{
            'expense_id': row[0],
            'group_id': row[1],
            'group_name': row[8],
            'description': row[2],
            'amount': Decimal(row[3]),
            'paid_by': row[4],
            'expense_type': row[5],
            'created_at': datetime.strptime(row[6], '%Y-%m-%d %H:%M:%S.%f'),
            'shares': json.loads(row[7])
        } for row in cursor.fetchall()]

    def delete_expense(self, expense_id: str) -> bool:
        try:
            cursor = self.conn.cursor()
            cursor.execute('DELETE FROM expenses WHERE expense_id = ?', (expense_id,))
            self.conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error:
            return False

    def close(self):
        self.conn.close()

    def fix_datetime_formats(self):
        cursor = self.conn.cursor()
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')
        
        # fix grps table
        cursor.execute('UPDATE groups SET created_at = ? WHERE created_at NOT LIKE "____-__-__ __:__:__._____"', (now,))
        

        # fix group_members table
        cursor.execute('UPDATE group_members SET joined_at = ? WHERE joined_at NOT LIKE "____-__-__ __:__:__._____"', (now,))
        

        # fix expenses table
        cursor.execute('UPDATE expenses SET created_at = ? WHERE created_at NOT LIKE "____-__-__ __:__:__._____"', (now,))
        

        self.conn.commit() 

    def create_receipt(self, receipt: 'Receipt') -> bool:
        try:
            cursor = self.conn.cursor()
            
            # insert receipt
            cursor.execute('''
                INSERT INTO receipts (
                    receipt_id, expense_id, merchant_name, transaction_date,
                    total, file_path, uploaded_by, subtotal, tax
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                receipt.receipt_id, receipt.expense_id, receipt.merchant_name,
                receipt.transaction_date.strftime('%Y-%m-%d %H:%M:%S.%f'),
                str(receipt.total), receipt.file_path, receipt.uploaded_by,
                str(receipt.subtotal), str(receipt.tax)
            ))
            
            # insert receipt items
            for item in receipt.items:
                cursor.execute('''
                    INSERT INTO receipt_items (
                        item_id, receipt_id, description, amount,
                        quantity, assigned_to
                    ) VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    item.item_id, receipt.receipt_id, item.description,
                    str(item.amount), item.quantity,
                    json.dumps(item.assigned_to or [])
                ))
            
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            logging.error(f"Error creating receipt: {str(e)}")
            return False

    def get_receipt(self, receipt_id: str) -> Optional[Dict]:
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM receipts WHERE receipt_id = ?
        ''', (receipt_id,))
        
        receipt_data = cursor.fetchone()
        if not receipt_data:
            return None
        
        # get receipt items
        cursor.execute('''
            SELECT * FROM receipt_items WHERE receipt_id = ?
        ''', (receipt_id,))
        
        items = []
        for item_row in cursor.fetchall():
            items.append({
                'item_id': item_row[0],
                'description': item_row[2],
                'amount': Decimal(item_row[3]),
                'quantity': item_row[4],
                'assigned_to': json.loads(item_row[5])
            })
        
        return {
            'receipt_id': receipt_data[0],
            'expense_id': receipt_data[1],
            'merchant_name': receipt_data[2],
            'transaction_date': datetime.strptime(receipt_data[3], '%Y-%m-%d %H:%M:%S.%f'),
            'total': Decimal(receipt_data[4]),
            'file_path': receipt_data[5],
            'uploaded_by': receipt_data[6],
            'subtotal': Decimal(receipt_data[7]),
            'tax': Decimal(receipt_data[8]),
            'items': items
        } 