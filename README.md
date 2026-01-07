# Expense Sharing App

A desktop application for managing shared expenses between groups of people.

## Features

- User Management
  - Create account
  - Login/Logout
  - User profile

- Group Management
  - Create groups
  - Add members to groups
  - View group details and summary

- Expense Management
  - Add expenses with different split types (Equal, Exact, Percentage)
  - Delete expenses
  - View expense history
  - Track balances between users

- Settlement System
  - View suggested settlements
  - Custom settlement options
  - Mark settlements as paid
  - Track settlement history

- Receipt Management
  - Add receipts
  - Split receipts between members
  - View receipt history

- Analytics
  - View group analytics
  - View user analytics


## Setup for .env file

1. Create a .env file in the root directory
2. Sign up for an Azure account at https://azure.microsoft.com/

3. Create a Document Intelligence resource in the Azure portal (it is free)
4. Get your endpoint URL and API key from the resource overview page
5. Add the following to your .env file, replacing with your values:
   ```
   AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT='your_endpoint_url'
   AZURE_DOCUMENT_INTELLIGENCE_KEY='your_api_key'
   ```



## Installation

1. Install required packages:

   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python gui.py
   ```
