import customtkinter as ctk
from tkinter import messagebox
from expense_manager import ExpenseManager
from decimal import Decimal
import json
from PIL import Image
import os
from datetime import datetime
from gui.receipt_dialog import ReceiptUploadDialog
from gui.charts_dialog import GroupAnalyticsDialog

# defining the color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class ExpenseSharingApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Expense Sharing App")
        self.root.geometry("1000x600")
        
        self.expense_manager = ExpenseManager()
        self.current_user = None
        
        
        
        #container
        self.main_container = ctk.CTkFrame(self.root)

        self.main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.show_login()
        
    def show_login(self):
        self.clear_main_container()
        


        #login frame
        login_frame = ctk.CTkFrame(self.main_container, width=400)
        login_frame.pack(expand=True, padx=20, pady=20)
        
        # window title
        ctk.CTkLabel(
            login_frame,
            text="Expense Sharing App",
            font=("Helvetica", 24, "bold")
        ).pack(pady=20)
        
        # email field
        email_entry = ctk.CTkEntry(
            login_frame,
            width=300,
            placeholder_text="Email"
        )
        email_entry.pack(pady=10)
        
        # password field
        password_entry = ctk.CTkEntry(
            login_frame,
            width=300,
            placeholder_text="Password",
            show="*"
        )
        password_entry.pack(pady=10)
        
        # login btn
        ctk.CTkButton(
            login_frame,
            text="Login",
            width=300,
            command=lambda: self.handle_login(email_entry.get(), password_entry.get())
        ).pack(pady=20)
        
        # signup btn
        ctk.CTkButton(
            login_frame,
            text="Sign up",
            width=300,
            fg_color="transparent",
            command=self.show_signup
        ).pack()
        


    def show_signup(self):
        self.clear_main_container()
        

        signup_frame = ctk.CTkFrame(self.main_container, width=400)
        signup_frame.pack(expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            signup_frame,
            text="Create Account",
            font=("Helvetica", 24, "bold")
        ).pack(pady=20)
        
        # name field
        name_entry = ctk.CTkEntry(
            signup_frame,
            width=300,
            placeholder_text="Full Name"
        )
        name_entry.pack(pady=10)
        
        # email field
        email_entry = ctk.CTkEntry(
            signup_frame,
            width=300,
            placeholder_text="Email"
        )
        email_entry.pack(pady=10)
        
        #password field
        password_entry = ctk.CTkEntry(
            signup_frame,
            width=300,
            placeholder_text="Password",
            show="*"
        )
        password_entry.pack(pady=10)
        
        # signup btn
        ctk.CTkButton(
            signup_frame,
            text="Sign Up",
            width=300,
            command=lambda: self.handle_signup(name_entry.get(), email_entry.get(), password_entry.get())
        ).pack(pady=20)
        
        # login btn
        ctk.CTkButton(
            signup_frame,
            text="Login",
            width=300,
            fg_color="transparent",
            command=self.show_login
        ).pack()
        
    def show_dashboard(self):
        if not self.current_user:
            messagebox.showerror("Error", "No user logged in")
            self.show_login()
            return
        
        self.clear_main_container()
        
        # two-column layout
        left_panel = ctk.CTkFrame(self.main_container, width=200)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        
        right_panel = ctk.CTkFrame(self.main_container)
        right_panel.pack(side="right", fill="both", expand=True)
        
        # left panel content
        ctk.CTkLabel(
            left_panel,
            text=f"Welcome,\n{self.current_user.name}",
            font=("Helvetica", 16, "bold")
        ).pack(pady=20)
        
        # navigation btns
        ctk.CTkButton(
            left_panel,
            text="My Groups",
            width=180,
            command=self.show_groups_tab,
            text_color="white",
            fg_color="#1f538d",
            hover_color="#164069"
        ).pack(pady=5)
        
        ctk.CTkButton(
            left_panel,
            text="Recent Activity", 
            width=180,
            command=self.show_activity_tab,
            text_color="white",
            fg_color="#1f538d",
            hover_color="#164069"
        ).pack(pady=5)
        
        # logout btn at bottom
        ctk.CTkButton(
            left_panel,
            text="Logout",
            width=180,
            fg_color="transparent",
            command=self.handle_logout
        ).pack(side="bottom", pady=20)
        
        # showing grps tab by default
        self.show_groups_tab(right_panel)
        
    def show_groups_tab(self, container=None):
        if container is None:
            container = self.main_container.winfo_children()[1]
            self.clear_container(container)
        
        # header with create group btn
        header = ctk.CTkFrame(container)
        header.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            header,
            text="My Groups",
            font=("Helvetica", 20, "bold")
        ).pack(side="left")
        
        ctk.CTkButton(
            header,
            text="Create New Group",
            command=self.show_create_group_dialog
        ).pack(side="right")
        
        # grps list
        groups_frame = ctk.CTkScrollableFrame(container)
        groups_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.update_groups_list(groups_frame)
        


    def show_group_details(self, group):

        # refresh the grp data before showing details
        self.expense_manager.refresh_group(group)
        
        self.clear_main_container()
        
        # three-panel layout
        left_panel = ctk.CTkFrame(self.main_container, width=200)
        left_panel.pack(side="left", fill="y", padx=(0, 10))
        
        center_panel = ctk.CTkFrame(self.main_container)
        center_panel.pack(side="left", fill="both", expand=True, padx=10)
        
        right_panel = ctk.CTkFrame(self.main_container, width=250)
        right_panel.pack(side="right", fill="y", padx=(10, 0))
        
        # left panel - members
        ctk.CTkLabel(
            left_panel,
            text="Members",
            font=("Helvetica", 16, "bold")
        ).pack(pady=10)
        
        for member in group.members:
            member_frame = ctk.CTkFrame(left_panel)
            member_frame.pack(fill="x", padx=10, pady=2)
            
            ctk.CTkLabel(
                member_frame,
                text=member.name
            ).pack(side="left")
        
        ctk.CTkButton(
            left_panel,
            text="Add Member",
            command=lambda: self.show_add_member_dialog(group)
        ).pack(pady=10)
        
        # center panel - expenses
        header = ctk.CTkFrame(center_panel)
        header.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            header,
            text=group.name,
            font=("Helvetica", 20, "bold")
        ).pack(side="left")
        
        #  container
        buttons_frame = ctk.CTkFrame(header, fg_color="transparent")
        buttons_frame.pack(side="right")
        
        # analytics btn
        ctk.CTkButton(
            buttons_frame,
            text="Analytics",
            command=lambda: self.show_group_analytics(group)
        ).pack(side="left", padx=5)
        
        # receipt upload btn
        ctk.CTkButton(
            buttons_frame,
            text="Upload Receipt",
            command=lambda: self.show_receipt_upload(group)
        ).pack(side="left", padx=5)
        
        # add expense btn
        ctk.CTkButton(
            buttons_frame,
            text="Add Expense",
            command=lambda: self.show_add_expense_dialog(group)
        ).pack(side="left", padx=5)
        
        expenses_frame = ctk.CTkScrollableFrame(center_panel)
        expenses_frame.pack(fill="both", expand=True)
        
        self.update_expenses_list(expenses_frame, group)
        
        # right panel - summary
        ctk.CTkLabel(
            right_panel,
            text="Summary",
            font=("Helvetica", 16, "bold")
        ).pack(pady=10)
        
        self.update_group_summary(right_panel, group)
        
        # add settle up btn
        ctk.CTkButton(
            right_panel,
            text="Settle Up",
            command=lambda: self.show_settle_up_dialog(group)
        ).pack(pady=10)
        
        # back btn
        ctk.CTkButton(
            right_panel,
            text="Back to Dashboard",
            fg_color="transparent",
            command=self.show_dashboard
        ).pack(side="bottom", pady=20)
        
    def show_create_group_dialog(self):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Create New Group")
        dialog.geometry("400x250")
        dialog.transient(self.root) 
        
        # center this dialog
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        


        ctk.CTkLabel(
            dialog,
            text="Create New Group",
            font=("Helvetica", 16, "bold")
        ).pack(pady=20)
        
        name_entry = ctk.CTkEntry(
            dialog,
            width=300,
            placeholder_text="Group Name"
        )
        name_entry.pack(pady=10)
        
        ctk.CTkButton(
            dialog,
            text="Create Group",
            width=200,
            command=lambda: self.handle_create_group(name_entry.get(), dialog)
        ).pack(pady=20)

    def show_add_expense_dialog(self, group):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Add Expense")
        dialog.geometry("500x600")
        dialog.transient(self.root) 
        
        ctk.CTkLabel(
            dialog,
            text="Add New Expense",
            font=("Helvetica", 16, "bold")
        ).pack(pady=10)
        
        # description
        desc_entry = ctk.CTkEntry(
            dialog,
            width=300,
            placeholder_text="Description"
        )
        desc_entry.pack(pady=10)
        
        # amount
        amount_entry = ctk.CTkEntry(
            dialog,
            width=300,
            placeholder_text="Amount"
        )
        amount_entry.pack(pady=10)
        
        # paid by
        paid_by_frame = ctk.CTkFrame(dialog)
        paid_by_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            paid_by_frame,
            text="Paid by:"
        ).pack(side="left")
        
        # create list of member names
        member_names = [member.name for member in group.members]
        paid_by_var = ctk.StringVar(value=self.current_user.name)
        paid_by_menu = ctk.CTkOptionMenu(
            paid_by_frame,
            values=member_names,
            variable=paid_by_var
        )
        paid_by_menu.pack(side="right")
        
        # split type
        split_frame = ctk.CTkFrame(dialog)
        split_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            split_frame,
            text="Split type:"
        ).pack(side="left")
        
        split_type = ctk.StringVar(value="EQUAL")
        split_menu = ctk.CTkOptionMenu(
            split_frame,
            values=["EQUAL", "EXACT", "PERCENTAGE"],
            variable=split_type,
            command=lambda x: self.update_split_options(x, shares_frame, group)
        )
        split_menu.pack(side="right")
        
        # shares frame (for custom splits)
        shares_frame = ctk.CTkFrame(dialog)
        shares_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(
            dialog,
            text="Add Expense",
            command=lambda: self.handle_add_expense(
                group,
                desc_entry.get(),
                amount_entry.get(),
                paid_by_var.get(), 
                split_type.get(),
                self.get_shares(shares_frame),
                dialog
            )
        ).pack(pady=20)


    def show_activity_tab(self, container=None):
        if container is None:
            container = self.main_container.winfo_children()[1]

            self.clear_container(container)
            
        # header
        header_frame = ctk.CTkFrame(container)
        header_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            header_frame,
            text="Recent Activity",
            font=("Helvetica", 20, "bold")
        ).pack(side="left")
        
        # activity list
        activity_frame = ctk.CTkScrollableFrame(container)
        activity_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # get all expenses from users grps
        all_expenses = []
        for group in self.current_user.groups:
            all_expenses.extend(group.expenses)
            
        # sort by date
        all_expenses.sort(key=lambda x: x.created_at, reverse=True)
        
        for expense in all_expenses[:20]:  # displaylast 20 activities
            activity_item = ctk.CTkFrame(activity_frame)
            activity_item.pack(fill="x", padx=5, pady=5)
            
            # left side - user and amount
            ctk.CTkLabel(
                activity_item,
                text=f"{expense.paid_by.name}",
                font=("Helvetica", 12, "bold")
            ).pack(side="left", padx=5)
            
            ctk.CTkLabel(
                activity_item,
                text=f"paid ${expense.amount}",
                font=("Helvetica", 12)
            ).pack(side="left", padx=2)
            
            # center - description and grp
            ctk.CTkLabel(
                activity_item,
                text=f"for {expense.description} in {expense.group.name}",
            ).pack(side="left", padx=10)
            
            # right - date
            ctk.CTkLabel(
                activity_item,
                text=expense.created_at.strftime("%Y-%m-%d %H:%M"),
                text_color="gray"
            ).pack(side="right", padx=10)

    def show_add_member_dialog(self, group):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Add Member to Group")
        dialog.geometry("400x300")
        
        ctk.CTkLabel(
            dialog,
            text="Add Member",
            font=("Helvetica", 16, "bold")
        ).pack(pady=10)
        
        # show available users not in group
        available_users = [
            user for user in self.expense_manager.users.values()
            if user not in group.members
        ]
        
        if not available_users:
            ctk.CTkLabel(
                dialog,
                text="No users avalable to add"
            ).pack(pady=20)
            return
            
        # create user selection
        selected_user = ctk.StringVar()
        for user in available_users:
            ctk.CTkRadioButton(
                dialog,
                text=f"{user.name} ({user.email})",
                variable=selected_user,
                value=user.user_id
            ).pack(pady=5)
            
        ctk.CTkButton(
            dialog,
            text="Add to Group",
            command=lambda: self.handle_add_member(
                group,
                self.expense_manager.users[selected_user.get()],
                dialog
            )
        ).pack(pady=20)

    def handle_login(self, email, password):
        if not email:
            messagebox.showerror("Error", "Enter your email")
            return
        
        user = self.expense_manager.get_user_by_email(email, password)
        if user is None:
            messagebox.showerror("Error", "Invalid email or password")
            return
        
        self.current_user = user
        messagebox.showinfo("Success", "Logged in successfully")
        self.show_dashboard()
        
    def handle_signup(self, name, email, password):
        if not name or not email or not password:
            messagebox.showerror("Error", "Fill all fields")
            return
        
        # check email
        if not '@' in email or not '.' in email:
            messagebox.showerror("Error", "Enter a valid email address")
            return
        
        user = self.expense_manager.create_user(name, email, password)
        if user is None:
            messagebox.showerror("Error", "Email already exists or unable to create user")
            return
        
        self.current_user = user
        messagebox.showinfo("Success", "Account created successfully")
        self.show_dashboard()
        
    def handle_logout(self):
        self.current_user = None
        self.show_login()
        
    def handle_create_group(self, name, dialog):
        if not name:
            messagebox.showerror("Error", "Enter a group name")
            return
            
        if not self.current_user:
            messagebox.showerror("Error", "No user logged in")
            dialog.destroy()
            self.show_login()
            return
            
        group = self.expense_manager.create_group(name, self.current_user)
        if group is None:
            messagebox.showerror("Error", "Unable to create group")
            return
            
        messagebox.showinfo("Success", "Group created successfully")
        dialog.destroy()
        self.show_dashboard()
        
    def handle_add_expense(self, group, description, amount_str, paid_by_name, split_type, shares, dialog):
        try:
            amount = Decimal(amount_str)
            if amount <= 0:
                messagebox.showerror("Error", "Amount has to be positive")
                return
        except:
            messagebox.showerror("Error", "Invalid amount")
            return
            
        if not description:
            messagebox.showerror("Error", "Enter a description")
            return
            
        # find the user object by name
        paid_by = None
        for member in group.members:
            if member.name == paid_by_name:
                paid_by = member
                break
            
        if not paid_by:
            messagebox.showerror("Error", "Invalid paid by user")
            return
        
        # handle different split types
        if split_type == "EQUAL":
            shares = None  #expense manager will handle equal splits
        elif split_type == "PERCENTAGE":
            if not shares:
                messagebox.showerror("Error", "Enter percentages for all members")
                return
            # validate percentages add up to 100
            total_percentage = sum(shares.values())
            if total_percentage != Decimal('100'):
                messagebox.showerror("Error", f"Percentages must add up to 100 (current sum: {total_percentage})")
                return
            # convert percentages to actual amounts
            shares = {user: (percentage * amount / Decimal('100')) for user, percentage in shares.items()}
        elif split_type == "EXACT":
            if not shares:
                messagebox.showerror("Error", "Please enter amounts for all members")
                return
            # validate amounts add up to total
            total_shares = sum(shares.values())
            if total_shares != amount:
                messagebox.showerror("Error", f"Amounts must add up to {amount} (current sum: {total_shares})")
                return
        
        expense = self.expense_manager.add_expense(
            description,
            amount,
            paid_by,
            group,
            split_type,
            shares
        )
        
        if expense:
            messagebox.showinfo("Success", "Expense added successfully")
            dialog.destroy()
            # refresh the grp details view
            self.expense_manager.refresh_group(group)
            self.show_group_details(group)
        else:
            messagebox.showerror("Error", "Unable to add expense")
        
    def update_groups_list(self, container):
        for group in self.current_user.groups:
            group_frame = ctk.CTkFrame(container)
            group_frame.pack(fill="x", padx=5, pady=5)
            
            ctk.CTkLabel(
                group_frame,
                text=group.name,
                font=("Helvetica", 12)
            ).pack(side="left", padx=10)
            
            ctk.CTkButton(
                group_frame,
                text="View Details",
                width=100,
                command=lambda g=group: self.show_group_details(g)
            ).pack(side="right", padx=10)
            
    def update_expenses_list(self, container, group):
        for expense in group.expenses:
            expense_frame = ctk.CTkFrame(container)
            expense_frame.pack(fill="x", padx=5, pady=5)
            
            # left side - description and amount
            info_frame = ctk.CTkFrame(expense_frame, fg_color="transparent")
            info_frame.pack(side="left", padx=10, fill="x", expand=True)
            
            ctk.CTkLabel(
                info_frame,
                text=expense.description,
                font=("Helvetica", 12, "bold")
            ).pack(side="left", padx=5)
            
            ctk.CTkLabel(
                info_frame,
                text=f"${expense.amount}",
                font=("Helvetica", 12)
            ).pack(side="left", padx=5)
            
            # right side - paid by, date, and delete btn
            meta_frame = ctk.CTkFrame(expense_frame, fg_color="transparent")
            meta_frame.pack(side="right", padx=10)
            
            ctk.CTkLabel(
                meta_frame,
                text=f"Paid by: {expense.paid_by.name}",
                font=("Helvetica", 12)
            ).pack(side="left", padx=5)
            
            ctk.CTkLabel(
                meta_frame,
                text=expense.created_at.strftime("%Y-%m-%d"),
                text_color="gray"
            ).pack(side="left", padx=5)
            
            # only show delete btn if current user is the one who paid
            if expense.paid_by == self.current_user:
                ctk.CTkButton(
                    meta_frame,
                    text="Delete",
                    fg_color="red",
                    width=60,
                    command=lambda e=expense: self.handle_delete_expense(group, e)
                ).pack(side="left", padx=5)

    def handle_delete_expense(self, group, expense):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this expense?"):
            if self.expense_manager.delete_expense(group, expense):
                messagebox.showinfo("Success", "Expense deleted successfully!")
                self.show_group_details(group)
            else:
                messagebox.showerror("Error", "Unable to delete expense")

    def clear_main_container(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()
            
    def update_split_options(self, split_type, shares_frame, group):
        self.clear_container(shares_frame)
        
        if split_type != "EQUAL":
            label_text = "Enter percentages:" if split_type == "PERCENTAGE" else "Enter amounts:"
            ctk.CTkLabel(
                shares_frame,
                text=label_text
            ).pack(pady=5)
            
            for member in group.members:
                share_frame = ctk.CTkFrame(shares_frame)
                share_frame.pack(fill="x", pady=2)
                
                ctk.CTkLabel(
                    share_frame,
                    text=member.name
                ).pack(side="left")
                
                share_entry = ctk.CTkEntry(share_frame, width=100)
                share_entry.pack(side="right")
                share_entry.member = member  # store reference to member

    def get_shares(self, shares_frame):
        if not shares_frame.winfo_children():
            return None
            
        shares = {}
        for share_frame in shares_frame.winfo_children()[1:]:  # skip label
            entry = share_frame.winfo_children()[1]  # get entry widget
            try:
                value = Decimal(entry.get() or 0)
                if value < 0:
                    messagebox.showerror("Error", f"Invalid negative value for {entry.member.name}")
                    return None
                shares[entry.member] = value
            except:
                messagebox.showerror("Error", f"Invalid value for {entry.member.name}")
                return None
        return shares

    def update_group_summary(self, container, group):
        # calculate total grp expenses
        total = sum(expense.amount for expense in group.expenses)
        
        ctk.CTkLabel(
            container,
            text=f"Total Expenses: ${total}"
        ).pack(pady=5)
        
        # show individual balances
        ctk.CTkLabel(
            container,
            text="Balances:",
            font=("Helvetica", 12, "bold")
        ).pack(pady=10)
        
        for member in group.members:
            balance_frame = ctk.CTkFrame(container)
            balance_frame.pack(fill="x", padx=10, pady=2)
            
            balances = self.expense_manager.get_user_balance(member)
            net_balance = sum(balances.values())
            
            ctk.CTkLabel(
                balance_frame,
                text=member.name
            ).pack(side="left")
            
            balance_text = f"${abs(net_balance)}"
            if net_balance > 0:
                balance_text = f"Gets back {balance_text}"
            elif net_balance < 0:
                balance_text = f"Owes {balance_text}"
            
            ctk.CTkLabel(
                balance_frame,
                text=balance_text,
                text_color="green" if net_balance >= 0 else "red"
            ).pack(side="right")

    def get_user_by_name(self, name, users):
        for user in users:
            if user.name == name:
                return user
        return None

    def clear_container(self, container):
        for widget in container.winfo_children():
            widget.destroy()

    def handle_add_member(self, group, user, dialog):
        if not user:
            messagebox.showerror("Error", "Please select a user")
            return
        
        if self.expense_manager.add_user_to_group(user, group):
            messagebox.showinfo("Success", "Member added successfully!")
            dialog.destroy()
            self.show_group_details(group)
        else:
            messagebox.showerror("Error", "Unable to add member to group")

    def show_settle_up_dialog(self, group):
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Settle Up")
        dialog.geometry("500x600")
        dialog.transient(self.root)
        
        # add tabs for suggested and custom settlements
        tabview = ctk.CTkTabview(dialog)
        tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        suggested_tab = tabview.add("Suggested Settlements")
        custom_tab = tabview.add("Custom Settlement")
        
        # suggested settlements tab
        settlements = self.calculate_settlements(group)
        if settlements:
            for payer, receiver, amount in settlements:
                payment_frame = ctk.CTkFrame(suggested_tab)
                payment_frame.pack(fill="x", padx=10, pady=5)
                
                ctk.CTkLabel(
                    payment_frame,
                    text=f"{payer.name} pays ${amount:.2f} to {receiver.name}",
                    font=("Helvetica", 12)
                ).pack(side="left", padx=5)
                
                ctk.CTkButton(
                    payment_frame,
                    text="Mark as Paid",
                    command=lambda p=payer, r=receiver, a=amount: self.handle_settlement(group, p, r, a, dialog)
                ).pack(side="right", padx=5)
        else:
            ctk.CTkLabel(
                suggested_tab,
                text="No payments to settle!"
            ).pack(pady=20)
        
        # custom settlement tab
        ctk.CTkLabel(
            custom_tab,
            text="Custom Settlement",
            font=("Helvetica", 16, "bold")
        ).pack(pady=10)
        
        # payer selection
        payer_frame = ctk.CTkFrame(custom_tab)
        payer_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            payer_frame,
            text="Payer:"
        ).pack(side="left", padx=5)
        
        payer_var = ctk.StringVar()
        payer_menu = ctk.CTkOptionMenu(
            payer_frame,
            values=[member.name for member in group.members],
            variable=payer_var
        )
        payer_menu.pack(side="right", padx=5)
        
        # receiver selection
        receiver_frame = ctk.CTkFrame(custom_tab)
        receiver_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            receiver_frame,
            text="Receiver:"
        ).pack(side="left", padx=5)
        
        receiver_var = ctk.StringVar()
        receiver_menu = ctk.CTkOptionMenu(
            receiver_frame,
            values=[member.name for member in group.members],
            variable=receiver_var
        )
        receiver_menu.pack(side="right", padx=5)
        
        # amount entry
        amount_frame = ctk.CTkFrame(custom_tab)
        amount_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            amount_frame,
            text="Amount: $"
        ).pack(side="left", padx=5)
        
        amount_entry = ctk.CTkEntry(amount_frame, width=100)
        amount_entry.pack(side="right", padx=5)
        
        # settle btn
        ctk.CTkButton(
            custom_tab,
            text="Settle Payment",
            command=lambda: self.handle_custom_settlement(
                group,
                payer_var.get(),
                receiver_var.get(),
                amount_entry.get(),
                dialog
            )
        ).pack(pady=20)

    def handle_custom_settlement(self, group, payer_name, receiver_name, amount_str, dialog):
        try:
            amount = Decimal(amount_str)
        except:
            messagebox.showerror("Error", "Invalid amount")
            return
        
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be positive")
            return
        
        if payer_name == receiver_name:
            messagebox.showerror("Error", "Payer and receiver cannot be the same")
            return
        
        payer = self.get_user_by_name(payer_name, group.members)
        receiver = self.get_user_by_name(receiver_name, group.members)
        
        if not payer or not receiver:
            messagebox.showerror("Error", "Invalid user selection")
            return
        
        self.handle_settlement(group, payer, receiver, amount, dialog)

    def calculate_settlements(self, group):
        # create a dictionary of net balances
        net_balances = {}
        for member in group.members:
            balances = self.expense_manager.get_user_balance(member)
            net_balances[member] = sum(balances.values())
        
        # separate debtors and creditors
        debtors = [(u, b) for u, b in net_balances.items() if b < 0]
        creditors = [(u, b) for u, b in net_balances.items() if b > 0]
        
        # sort by amount
        debtors.sort(key=lambda x: x[1])
        creditors.sort(key=lambda x: x[1], reverse=True)
        
        settlements = []
        
        # calculate settlements
        while debtors and creditors:
            debtor, debt = debtors[0]
            creditor, credit = creditors[0]
            
            amount = min(abs(debt), credit)
            settlements.append((debtor, creditor, amount))
            
            new_debt = debt + amount
            new_credit = credit - amount
            
            if new_debt == 0:
                debtors.pop(0)
            else:
                debtors[0] = (debtor, new_debt)
            
            if new_credit == 0:
                creditors.pop(0)
            else:
                creditors[0] = (creditor, new_credit)
        
        return settlements

    def handle_settlement(self, group, payer, receiver, amount, dialog):
        # create a settlement expense
        description = f"Settlement payment to {receiver.name}"
        expense = self.expense_manager.add_expense(
            description,
            amount,
            payer,
            group,
            "EXACT",
            {receiver: amount}
        )
        
        if expense:
            messagebox.showinfo("Success", "Settlement recorded successfully!")
            dialog.destroy()
            self.expense_manager.refresh_group(group)  # refresh before showing details
            self.show_group_details(group)
        else:
            messagebox.showerror("Error", "Unable to record settlement")

    def show_receipt_upload(self, group):
        if not self.current_user:
            messagebox.showerror("Error", "Please log in first")
            return
        
        try:
            dialog = ReceiptUploadDialog(
                self.root,
                group,
                self.current_user,
                self.expense_manager
            )
            
            # make dialog modal
            dialog.dialog.grab_set()
            dialog.dialog.focus_set()
            
            # wait for dialog to close
            self.root.wait_window(dialog.dialog)
            
            # refresh grp details
            self.show_group_details(group)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open receipt upload: {str(e)}")

    def show_group_analytics(self, group):
        if not self.current_user:
            messagebox.showerror("Error", "Please log in first")
            return
        
        try:
            dialog = GroupAnalyticsDialog(
                self.root,
                group,
                self.expense_manager
            )
            
            # make dialog modal
            dialog.dialog.grab_set()
            dialog.dialog.focus_set()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to show analytics: {str(e)}")
            # print(str(e))

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = ExpenseSharingApp()
    app.run() 