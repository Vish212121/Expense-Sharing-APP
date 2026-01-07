from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Optional
from dataclasses import dataclass
import uuid

@dataclass
class ReceiptItem:
    item_id: str
    description: str
    amount: Decimal
    quantity: int = 1
    assigned_to: List[str] = None  # list of user_ids
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ReceiptItem':
        return cls(
            item_id=str(uuid.uuid4()),
            description=data['description'],
            amount=data['amount'],
            quantity=data.get('quantity', 1),
            assigned_to=[]
        )

@dataclass
class Receipt:
    receipt_id: str
    expense_id: Optional[str]
    merchant_name: str
    transaction_date: datetime
    total: Decimal
    items: List[ReceiptItem]
    file_path: str
    uploaded_by: str
    subtotal: Decimal
    tax: Decimal
    
    @classmethod
    def from_processor_result(cls, data: Dict, file_path: str, uploaded_by: str) -> 'Receipt':
        return cls(
            receipt_id=str(uuid.uuid4()),
            expense_id=None,  # will be set once  expense is created
            merchant_name=data['merchant_name'],
            transaction_date=data['transaction_date'],
            total=data['total'],
            items=[ReceiptItem.from_dict(item) for item in data['items']],
            file_path=file_path,
            uploaded_by=uploaded_by,
            subtotal=data['subtotal'],
            tax=data['tax']
        ) 