import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from decimal import Decimal
from datetime import datetime, timedelta
from collections import defaultdict
import calendar

class GroupAnalyticsDialog:
    def __init__(self, parent, group, expense_manager):
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title(f"Analytics - {group.name}")
        self.dialog.geometry("1000x600")
        self.dialog.transient(parent)
        
        self.group = group
        self.expense_manager = expense_manager
        
        # config style
        plt.style.use('bmh')  # Using 'bmh' because for some random reason seaborn is not working
        
        # set custom colors and style
        plt.rcParams['axes.prop_cycle'] = plt.cycler(color=['#3B8ED0', '#1F6AA5', '#14486B', '#5B9FE3', '#7BB2E3'])
        plt.rcParams['figure.facecolor'] = '#2B2B2B'
        plt.rcParams['axes.facecolor'] = '#2B2B2B'
        plt.rcParams['axes.labelcolor'] = 'white'
        plt.rcParams['axes.edgecolor'] = 'white'
        plt.rcParams['text.color'] = 'white'
        plt.rcParams['xtick.color'] = 'white'
        plt.rcParams['ytick.color'] = 'white'
        
        self.setup_ui()
        
    def setup_ui(self):
        # left panel for chart selection
        left_panel = ctk.CTkFrame(self.dialog, width=200)
        left_panel.pack(side="left", fill="y", padx=10, pady=10)
        

        ctk.CTkLabel(
            left_panel,
            text="Charts",
            font=("Helvetica", 16, "bold")
        ).pack(pady=10)
        
        # chart selection btn
        charts = [
            ("Monthly Spending", self.show_monthly_spending),
            ("Member Contributions", self.show_member_contributions),
            ("Owing Summary", self.show_owing_summary)
        ]

        
        for chart_name, command in charts:
            ctk.CTkButton(
                left_panel,
                text=chart_name,
                command=command,
                width=180
            ).pack(pady=5)
        
        # right panel for chart display
        self.right_panel = ctk.CTkFrame(self.dialog)
        self.right_panel.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        

        # show default chart
        self.show_monthly_spending()
        

    def clear_chart_area(self):
        for widget in self.right_panel.winfo_children():
            widget.destroy()
            
    def show_monthly_spending(self):
        self.clear_chart_area()
        
        # prepare data
        expenses_by_month = defaultdict(Decimal)
        for expense in self.group.expenses:
            month_key = expense.created_at.strftime('%Y-%m')

            expenses_by_month[month_key] += expense.amount

        # sort by date
        months = sorted(expenses_by_month.keys())
        amounts = [float(expenses_by_month[m]) for m in months]
        

        # create figure with dark background
        fig = Figure(figsize=(10, 6), facecolor='#2B2B2B')
        ax = fig.add_subplot(111)
        ax.set_facecolor('#2B2B2B')
        

        # pplot
        bars = ax.bar(range(len(months)), amounts, color='#3B8ED0')
        ax.set_xticks(range(len(months)))
        ax.set_xticklabels([datetime.strptime(m, '%Y-%m').strftime('%b %Y') for m in months], rotation=45)
        
        ax.set_title('Monthly Spending', color='white', pad=20)
        ax.set_ylabel('Amount ($)', color='white')
        
        # add value labels on top of bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'${height:,.0f}',
                    ha='center', va='bottom', color='white')

        # add canvas
        canvas = FigureCanvasTkAgg(fig, master=self.right_panel)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        

    def show_member_contributions(self):
        self.clear_chart_area()

        # prepare data
        paid_amounts = defaultdict(Decimal)
        for expense in self.group.expenses:

            paid_amounts[expense.paid_by.name] += expense.amount
            
        names = list(paid_amounts.keys())
        amounts = [float(paid_amounts[name]) for name in names]
        
        # create figure with dark background
        fig = Figure(figsize=(10, 6), facecolor='#2B2B2B')
        ax = fig.add_subplot(111)
        ax.set_facecolor('#2B2B2B')
        

        # plot pie chart
        wedges, texts, autotexts = ax.pie(amounts, labels=names, autopct='%1.1f%%', 
                                         startangle=90, colors=plt.rcParams['axes.prop_cycle'].by_key()['color'])

        
        # set colors for text
        for text in texts:
            text.set_color('white')

        for autotext in autotexts:
            autotext.set_color('white')
        
        ax.set_title('Member Contributions', color='white', pad=20)
        
        # add canvas
        canvas = FigureCanvasTkAgg(fig, master=self.right_panel)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        

    def show_owing_summary(self):


        self.clear_chart_area()
        
        # get all balances between members
        balances = []
        for member in self.group.members:
            for other_member, amount in member.balances.items():

                if amount > 0:  # only show positive balances (owing)
                    balances.append({
                        'from': other_member.name,
                        'to': member.name,
                        'amount': float(amount)
                    })

        
        if not balances:
            # show message if no balances
            ctk.CTkLabel(
                self.right_panel,
                text="No outstanding balances",
                font=("Helvetica", 16)
            ).pack(pady=20)

            return
        
        # create figure with dark background
        fig = Figure(figsize=(10, 6), facecolor='#2B2B2B')
        ax = fig.add_subplot(111)
        ax.set_facecolor('#2B2B2B')
        

        # prepare data for plotting
        labels = [f"{b['from']} → {b['to']}" for b in balances]
        amounts = [b['amount'] for b in balances]
        

        # plot horizontal bars
        bars = ax.barh(range(len(labels)), amounts, color='#3B8ED0')
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels(labels, color='white')
        

        ax.set_title('Outstanding Balances', color='white', pad=20)
        ax.set_xlabel('Amount ($)', color='white')
        
        # add value labels on bars with offset instead of padding
        for bar in bars:
            width = bar.get_width()

            ax.text(width + (max(amounts) * 0.02),  # Add small offset
                    bar.get_y() + bar.get_height()/2.,
                    f'${width:,.2f}',
                    ha='left', va='center', color='white')
        
        # adjust layout to prevent label cutoff
        fig.tight_layout()
        

        # add canvas
        canvas = FigureCanvasTkAgg(fig, master=self.right_panel)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True) 