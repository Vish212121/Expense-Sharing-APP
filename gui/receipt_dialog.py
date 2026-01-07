import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import os
from typing import Optional, Dict, List
from receipt_models.receipt import Receipt, ReceiptItem
from utils.receipt_processor import ReceiptProcessor
import shutil
from decimal import Decimal
import logging

class ReceiptUploadDialog:
    def __init__(self, parent, group, current_user, expense_manager):
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Upload Receipt")
        self.dialog.geometry("800x600")
        self.dialog.transient(parent)
        
        self.group = group
        self.current_user = current_user
        self.expense_manager = expense_manager

        self.receipt_processor = ReceiptProcessor()
        self.receipt: Optional[Receipt] = None
        
        self.setup_ui()
        
    def setup_ui(self):
        # left panel for receipt img
        self.left_panel = ctk.CTkFrame(self.dialog, width=400)
        self.left_panel.pack(side="left", fill="y", padx=10, pady=10)
        
        # upload btn
        self.upload_btn = ctk.CTkButton(
            self.left_panel,
            text="Upload Receipt",

            command=self.handle_upload
        )
        self.upload_btn.pack(pady=10)
        
        # img preview
        self.preview_label = ctk.CTkLabel(
            self.left_panel,
            text="Receipt Preview",
            font=("Helvetica", 12)
        )


        self.preview_label.pack(pady=5)
        
        self.image_label = ctk.CTkLabel(self.left_panel, text="")
        self.image_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # right panel for receipt details
        self.right_panel = ctk.CTkFrame(self.dialog)
        self.right_panel.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        # initially hide the details panel
        self.details_container = None
        
    def handle_upload(self):
        file_path = filedialog.askopenfilename(
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("PDF files", "*.pdf")

            ]
        )
        
        if not file_path:
            return
            
        try:
            # show loading state
            self.upload_btn.configure(state="disabled", text="Processing...")

            self.preview_label.configure(text="Processing receipt...")
            self.dialog.update()
            
            # validate file size
            file_size = os.path.getsize(file_path) / (1024 * 1024)  # size in mb
            if file_size > 10:  # 10mb limit
                raise ValueError("File size too large. Please use a file under 10MB.")
            
            # create receipts directory if it doesn't exist
            os.makedirs("receipts/original", exist_ok=True)
            os.makedirs("receipts/thumbnails", exist_ok=True)
            
            # copy file to receipts directory
            new_path = f"receipts/original/{os.path.basename(file_path)}"
            shutil.copy2(file_path, new_path)



            
            # process receipt
            receipt_data = self.receipt_processor.process_receipt(new_path)
            
            if not receipt_data['items']:
                raise ValueError("No items could be extracted from the receipt")
            
            # create receipt object
            self.receipt = Receipt.from_processor_result(
                receipt_data,
                new_path,
                self.current_user.user_id
            )
            
            # show receipt details
            self.show_receipt_details()
            self.show_image_preview(new_path)
            self.preview_label.configure(text="Receipt Preview")
            
        except ValueError as e:
            messagebox.showerror("Validation Error", str(e))
            self.preview_label.configure(text="Upload failed")
        except Exception as e:
            messagebox.showerror("Processing Error", f"Failed to process receipt: {str(e)}")
            self.preview_label.configure(text="Upload failed")
            logging.error(f"Receipt processing error: {str(e)}", exc_info=True)
        finally:
            self.upload_btn.configure(state="normal", text="Upload Receipt")
            self.dialog.update()
    def show_image_preview(self, image_path: str):
        # load and resize img for preview
        image = Image.open(image_path)
        image.thumbnail((350, 350))  # resize for preview
        photo = ImageTk.PhotoImage(image)
        
        self.image_label.configure(image=photo)
        self.image_label.image = photo  # keep reference
        
    def show_receipt_details(self):
        if self.details_container:
            self.details_container.destroy()
            
        self.details_container = ctk.CTkFrame(self.right_panel)
        self.details_container.pack(fill="both", expand=True)
        
        # merchant and date
        header = ctk.CTkFrame(self.details_container)
        header.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            header,
            text=f"Merchant: {self.receipt.merchant_name}",

            font=("Helvetica", 14, "bold")
        ).pack(side="left")
        
        ctk.CTkLabel(
            header,
            text=self.receipt.transaction_date.strftime("%Y-%m-%d %H:%M"),

            font=("Helvetica", 12)
        ).pack(side="right")
        
        # add total split btns
        split_buttons_frame = ctk.CTkFrame(self.details_container)
        split_buttons_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            split_buttons_frame,
            text="Split Total:",
            font=("Helvetica", 12, "bold")
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            split_buttons_frame,
            text="Equal",
            width=80,
            command=lambda: self.split_total("EQUAL")
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            split_buttons_frame,
            text="Exact",
            width=80,
            command=lambda: self.split_total("EXACT")
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            split_buttons_frame,
            text="Percentage",
            width=80,
            command=lambda: self.split_total("PERCENTAGE")
        ).pack(side="left", padx=5)
        
        # items list    
        items_frame = ctk.CTkScrollableFrame(self.details_container)
        items_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        for item in self.receipt.items:
            item_frame = ctk.CTkFrame(items_frame)
            item_frame.pack(fill="x", pady=2)
            
            ctk.CTkLabel(
                item_frame,
                text=item.description,
                font=("Helvetica", 12)
            ).pack(side="left", padx=5)
            
            ctk.CTkLabel(
                item_frame,
                text=f"${item.amount} x{item.quantity}",
                font=("Helvetica", 12)
            ).pack(side="right", padx=5)
            
            # split btn for each item
            ctk.CTkButton(
                item_frame,
                text="Split",
                width=60,
                command=lambda i=item: self.show_split_dialog(i)
            ).pack(side="right", padx=5)
            
        # totals
        totals_frame = ctk.CTkFrame(self.details_container)
        totals_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(
            totals_frame,
            text=f"Subtotal: ${self.receipt.subtotal}",
            font=("Helvetica", 12)
        ).pack(side="left")
        
        ctk.CTkLabel(
            totals_frame,

            text=f"Tax: ${self.receipt.tax}",
            font=("Helvetica", 12)
        ).pack(side="left", padx=20)
        
        ctk.CTkLabel(
            totals_frame,
            text=f"Total: ${self.receipt.total}",
            font=("Helvetica", 14, "bold")
        ).pack(side="right")
        



        # create expense btn
        ctk.CTkButton(
            self.details_container,
            text="Create Expense",
            command=self.create_expense
        ).pack(pady=10)
        
        # add member shares summary
        self.show_member_shares_summary()

    def show_split_dialog(self, item: ReceiptItem):
        dialog = ctk.CTkToplevel(self.dialog)
        dialog.title(f"Split {item.description}")
        dialog.geometry("400x500")
        dialog.transient(self.dialog)
        
        # header
        ctk.CTkLabel(
            dialog,
            text=f"Split ${item.amount}",
            font=("Helvetica", 16, "bold")
        ).pack(pady=10)
        
        # split type selection
        split_type = ctk.StringVar(value="EQUAL")
        
        split_frame = ctk.CTkFrame(dialog)
        split_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkRadioButton(
            split_frame,
            text="Equal Split",
            variable=split_type,
            value="EQUAL",
            command=lambda: self.update_split_view(split_type.get(), members_frame, item)
        ).pack(side="left", padx=10)
        
        ctk.CTkRadioButton(
            split_frame,
            text="Custom Split",
            variable=split_type,
            value="CUSTOM",
            command=lambda: self.update_split_view(split_type.get(), members_frame, item)
        ).pack(side="left", padx=10)
        
        # members list with split amounts
        members_frame = ctk.CTkScrollableFrame(dialog)
        members_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # initialize with equal split
        self.update_split_view("EQUAL", members_frame, item)
        
        # save btn
        ctk.CTkButton(
            dialog,
            text="Save Split",
            command=lambda: self.save_split(item, members_frame, split_type.get(), dialog)
        ).pack(pady=10)

    def update_split_view(self, split_type: str, container: ctk.CTkScrollableFrame, item: ReceiptItem):
        # clear container
        for widget in container.winfo_children():
            widget.destroy()
        

        if split_type == "EQUAL":
            # cal equal shares only for selected members
            selected_count = sum(1 for w in container.winfo_children() if w.winfo_children()[0].get())
            selected_count = selected_count if selected_count > 0 else len(self.group.members)
            amount_per_person = item.amount / selected_count
            
            for member in self.group.members:

                member_frame = ctk.CTkFrame(container)
                member_frame.pack(fill="x", pady=2)
                
                var = ctk.BooleanVar(value=True)
                check = ctk.CTkCheckBox(
                    member_frame,
                    text=member.name,
                    variable=var,
                    command=lambda: self.recalculate_equal_shares(container, item)
                )
                check.pack(side="left", padx=5)
                check.member = member
                
                amount_label = ctk.CTkLabel(
                    member_frame,
                    text=f"${amount_per_person:.2f}"
                )
                amount_label.pack(side="right", padx=5)
        else:
            for member in self.group.members:
                member_frame = ctk.CTkFrame(container)
                member_frame.pack(fill="x", pady=2)
                
                var = ctk.BooleanVar(value=True)
                check = ctk.CTkCheckBox(
                    member_frame,
                    text=member.name,
                    variable=var
                )
                check.pack(side="left", padx=5)
                check.member = member
                
                entry = ctk.CTkEntry(member_frame, width=100)
                entry.insert(0, "0.00")
                entry.pack(side="right", padx=5)
                entry.member = member

    def save_split(self, item: ReceiptItem, container: ctk.CTkScrollableFrame, split_type: str, dialog: ctk.CTkToplevel):
        selected_members = []
        shares = {}
        
        # first get selected members
        for member_frame in container.winfo_children():
            checkbox = member_frame.winfo_children()[0]
            if checkbox.get():  # if member is selected
                member = checkbox.member
                selected_members.append(member)
        
        # then calculate shares based on final selected members count
        for member_frame in container.winfo_children():
            checkbox = member_frame.winfo_children()[0]
            if checkbox.get():  # if member is selected
                member = checkbox.member
                
                if split_type == "EQUAL":
                    shares[member] = item.amount / len(selected_members)
                else:
                    entry = member_frame.winfo_children()[-1]
                    try:
                        amount = Decimal(entry.get())
                        shares[member] = amount
                    except:
                        messagebox.showerror("Error", f"Invalid amount for {member.name}")
                        return
        
        # validate total equals item amount
        total = sum(shares.values())
        if total != item.amount:
            messagebox.showerror("Error", f"Total amount ({total}) must equal item amount ({item.amount})")
            return
        
        # update item's assigned_to list
        item.assigned_to = [member.user_id for member in selected_members]
        item.shares = shares
        
        dialog.destroy()
        self.show_receipt_details()  # refresh display

    def create_expense(self):
        # validate all items have been split
        unsplit_items = [item for item in self.receipt.items if not item.assigned_to]
        if unsplit_items:
            messagebox.showerror("Error", "Please split all items before creating expense")
            return
        
        try:
            # create expense for each item
            for item in self.receipt.items:
                expense = self.expense_manager.add_expense(
                    description=item.description,
                    amount=item.amount,
                    paid_by=self.current_user,
                    group=self.group,
                    expense_type="EXACT",
                    shares=item.shares
                )
                if not expense:
                    raise Exception(f"Failed to create expense for {item.description}")
            
            messagebox.showinfo("Success", "Expenses created successfully!")
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create expenses: {str(e)}")

    def split_total(self, split_type: str):
        dialog = ctk.CTkToplevel(self.dialog)
        dialog.title(f"Split Total Amount (${self.receipt.total})")


        dialog.geometry("400x500")
        dialog.transient(self.dialog)
        
        # header
        ctk.CTkLabel(
            dialog,
            text=f"Split ${self.receipt.total}",
            font=("Helvetica", 16, "bold")
        ).pack(pady=10)
        
        # members list with split amounts
        members_frame = ctk.CTkScrollableFrame(dialog)
        members_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        if split_type == "EQUAL":
            amount_per_person = self.receipt.total / len(self.group.members)
            for member in self.group.members:
                member_frame = ctk.CTkFrame(members_frame)
                member_frame.pack(fill="x", pady=2)
                
                ctk.CTkLabel(
                    member_frame,
                    text=member.name
                ).pack(side="left", padx=5)
                
                ctk.CTkLabel(
                    member_frame,
                    text=f"${amount_per_person:.2f}"
                ).pack(side="right", padx=5)
        
        elif split_type == "EXACT":
            for member in self.group.members:
                member_frame = ctk.CTkFrame(members_frame)
                member_frame.pack(fill="x", pady=2)
                
                ctk.CTkLabel(
                    member_frame,
                    text=member.name
                ).pack(side="left", padx=5)
                
                entry = ctk.CTkEntry(member_frame, width=100)
                entry.insert(0, "0.00")
                entry.pack(side="right", padx=5)
                entry.member = member
        
        else:  # PERCENTAGE
            total_percentage = Decimal('0')
            for member in self.group.members:
                member_frame = ctk.CTkFrame(members_frame)
                member_frame.pack(fill="x", pady=2)
                
                ctk.CTkLabel(
                    member_frame,
                    text=member.name
                ).pack(side="left", padx=5)
                
                entry = ctk.CTkEntry(member_frame, width=100)
                entry.insert(0, "0")
                entry.pack(side="right", padx=5)
                entry.member = member
                
                ctk.CTkLabel(
                    member_frame,
                    text="%"
                ).pack(side="right")
        
        # save btn
        ctk.CTkButton(
            dialog,
            text="Apply Split",
            command=lambda: self.apply_total_split(split_type, members_frame, dialog)
        ).pack(pady=10)

    def apply_total_split(self, split_type: str, members_frame: ctk.CTkScrollableFrame, dialog: ctk.CTkToplevel):
        try:
            shares = {}
            total = self.receipt.total
            
            if split_type == "EQUAL":
                amount_per_person = total / len(self.group.members)
                shares = {member: amount_per_person for member in self.group.members}
            
            elif split_type == "EXACT":
                for member_frame in members_frame.winfo_children():
                    entry = member_frame.winfo_children()[-1]
                    amount = Decimal(entry.get())
                    shares[entry.member] = amount
                    
                # validate total
                if sum(shares.values()) != total:
                    raise ValueError(f"Total amount must equal {total}")
            
            else:  # PERCENTAGE
                total_percentage = Decimal('0')
                for member_frame in members_frame.winfo_children():
                    entry = member_frame.winfo_children()[-2]  # account for % label
                    percentage = Decimal(entry.get())
                    total_percentage += percentage
                    shares[entry.member] = (percentage / Decimal('100')) * total
                
                if total_percentage != 100:
                    raise ValueError("Total percentage must equal 100%")
                
                
            
            # apply shares to all items proportionally
            for item in self.receipt.items:
                item_shares = {}
                for member, share in shares.items():
                    item_shares[member] = (share / total) * item.amount
                item.shares = item_shares
                item.assigned_to = [member.user_id for member in shares.keys()]
            
            dialog.destroy()
            self.show_receipt_details()  # refresh display
            messagebox.showinfo("Success", "Split applied to all items")
            
        except (ValueError, decimal.InvalidOperation) as e:
            messagebox.showerror("Error", str(e))

    def recalculate_equal_shares(self, container: ctk.CTkScrollableFrame, item: ReceiptItem):
        selected_count = sum(1 for w in container.winfo_children() if w.winfo_children()[0].get())
        if selected_count == 0:
            return
        
        amount_per_person = item.amount / selected_count
        
        for member_frame in container.winfo_children():
            checkbox = member_frame.winfo_children()[0]
            amount_label = member_frame.winfo_children()[-1]
            if checkbox.get():
                amount_label.configure(text=f"${amount_per_person:.2f}")
            else:
                amount_label.configure(text="$0.00")

    def show_member_shares_summary(self):
        summary_frame = ctk.CTkFrame(self.details_container)
        summary_frame.pack(fill="x", padx=10, pady=10)
        
        # header
        ctk.CTkLabel(
            summary_frame,
            text="Share Summary",
            font=("Helvetica", 14, "bold")
        ).pack(pady=5)
        
        # cal total shares for each member
        member_shares = {}
        for item in self.receipt.items:
            if hasattr(item, 'shares'):
                for member, amount in item.shares.items():
                    if member not in member_shares:
                        member_shares[member] = Decimal('0')
                    member_shares[member] += amount
        
        # display each member's share
        for member in self.group.members:
            share_frame = ctk.CTkFrame(summary_frame)
            share_frame.pack(fill="x", pady=2)
            
            # member name
            ctk.CTkLabel(
                share_frame,
                text=member.name,
                font=("Helvetica", 12)
            ).pack(side="left", padx=5)
            
            # member's total share
            share_amount = member_shares.get(member, Decimal('0'))
            ctk.CTkLabel(
                share_frame,
                text=f"${share_amount:.2f}",
                font=("Helvetica", 12)
            ).pack(side="right", padx=5)
            
            # add percentage%
            if self.receipt.total > 0:
                percentage = (share_amount / self.receipt.total) * 100
                ctk.CTkLabel(
                    share_frame,
                    text=f"({percentage:.1f}%)",
                    font=("Helvetica", 12),
                    text_color="gray"
                ).pack(side="right", padx=5) 