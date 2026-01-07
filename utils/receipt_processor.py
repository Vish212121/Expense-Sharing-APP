from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential
from decimal import Decimal
import os
from dotenv import load_dotenv
from datetime import datetime
from typing import Dict, List, Optional
import logging

# load env variables
load_dotenv()

class ReceiptProcessor:

    def __init__(self):
        #azure credentials
        endpoint = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT")
        key = os.getenv("AZURE_DOCUMENT_INTELLIGENCE_KEY")
        

        if not endpoint or not key:
            raise ValueError("Azure credentials not found in environment variables")
            
        self.client = DocumentIntelligenceClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(key)
        )

    def process_receipt(self, file_path: str) -> Dict:
        try:
            with open(file_path, "rb") as image:
                document_bytes = image.read()
                poller = self.client.begin_analyze_document(
                    "prebuilt-receipt", 
                    body=document_bytes,
                    locale="en-US"
                )
                result = poller.result()

                if len(result.documents) == 0:
                    raise ValueError("No receipt found in image")

                receipt = result.documents[0]
                
                # extract receipt info with confidence values
                merchant_name = receipt.fields.get("MerchantName")
                transaction_date = receipt.fields.get("TransactionDate")
                total = receipt.fields.get("Total")
                subtotal = receipt.fields.get("Subtotal")
                tax = receipt.fields.get("TotalTax")


                receipt_data = {
                    'merchant_name': merchant_name.value_string if merchant_name else "Unknown Merchant",
                    'transaction_date': transaction_date.value_date if transaction_date else datetime.now(),
                    'total': Decimal(str(total.value_currency.amount)) if total else Decimal('0'),
                    'items': [],
                    'subtotal': Decimal(str(subtotal.value_currency.amount)) if subtotal else Decimal('0'),
                    'tax': Decimal(str(tax.value_currency.amount)) if tax else Decimal('0'),
                    'confidence': {
                        'merchant_name': merchant_name.confidence if merchant_name else 0,
                        'total': total.confidence if total else 0,
                        'tax': tax.confidence if tax else 0
                    }
                }

                # extract items with confidence values
                items_field = receipt.fields.get("Items")
                if items_field:
                    for item in items_field.value_array:

                        try:
                            item_obj = item.value_object
                            description = item_obj.get("Description")
                            quantity = item_obj.get("Quantity")
                            total_price = item_obj.get("TotalPrice")
                            
                            item_data = {
                                'description': description.value_string if description else "Unknown Item",
                                'quantity': quantity.value_number if quantity else 1,
                                'amount': Decimal(str(total_price.value_currency.amount)) if total_price else Decimal('0'),
                                'confidence': {
                                    'description': description.confidence if description else 0,
                                    'amount': total_price.confidence if total_price else 0
                                }
                            }
                            
                            # only add items with price > 0
                            if item_data['amount'] > 0:
                                receipt_data['items'].append(item_data)

                                
                        except (AttributeError, ValueError) as e:
                            logging.warning(f"Skipping invalid item: {str(e)}")
                            continue

                # if no valid items found, create single item with total
                if not receipt_data['items'] and receipt_data['total'] > 0:

                    receipt_data['items'] = [{
                        'description': "Total Amount",
                        'amount': receipt_data['total'],
                        'quantity': 1,
                        'confidence': {
                            'description': 1.0,
                            'amount': total.confidence if total else 0
                        }
                    }]

                # log confidence values for debugging
                logging.info(f"Receipt processing confidence values: {receipt_data['confidence']}")
                

                return receipt_data

        except Exception as e:
            logging.error(f"Error processing receipt: {str(e)}")
            raise

    def get_field_value(self, field_name, parent=None, default=None):
        try:
            field = parent.fields.get(field_name) if parent else self.fields.get(field_name)

            if field and hasattr(field, 'value'):
                return field.value
            return default
        except (AttributeError, KeyError):
            return default 