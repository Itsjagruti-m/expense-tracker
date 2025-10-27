import matplotlib.pyplot as plt
import seaborn as sns
import os


class ExpenseVisualizer:
    def __init__(self, analytics, budget_manager):
        self.analytics = analytics
        self.budget_manager = budget_manager
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (10, 6)

    def plot_category_pie_chart(self, save_path=None):
        """Create pie chart for expenses by category"""
        data = self.analytics.get_category_totals()

        if data.empty:
            print("No data to plot")
            return None

        plt.figure(figsize=(10, 8))
        colors = sns.color_palette('Set3', len(data))

        plt.pie(data['Total'], labels=data['Category'],
                autopct='%1.1f%%', startangle=90, colors=colors)
        plt.title('Expenses by Category', fontsize=16, fontweight='bold')
        plt.axis('equal')

        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, bbox_inches='tight', dpi=300)

        return plt

    def plot_category_bar_chart(self, save_path=None):
        """Create bar chart for expenses by category"""
        data = self.analytics.get_category_totals()

        if data.empty:
            print("No data to plot")
            return None

        plt.figure(figsize=(12, 6))
        colors = sns.color_palette('viridis', len(data))

        plt.bar(data['Category'], data['Total'], color=colors)
        plt.xlabel('Category', fontsize=12, fontweight='bold')
        plt.ylabel('Amount (₹)', fontsize=12, fontweight='bold')
        plt.title('Total Expenses by Category',
                  fontsize=16, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.grid(axis='y', alpha=0.3)

        # Add value labels on bars
        for i, v in enumerate(data['Total']):
            plt.text(i, v + max(data['Total']) * 0.01,
                     f'₹{v:.2f}', ha='center', va='bottom')

        plt.tight_layout()

        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, bbox_inches='tight', dpi=300)

        return plt

    def plot_monthly_trend(self, save_path=None):
        """Create line chart for monthly spending trend"""
        data = self.analytics.get_monthly_totals()

        if data.empty:
            print("No data to plot")
            return None

        plt.figure(figsize=(12, 6))

        plt.plot(data['Month'], data['Total'],
                 marker='o', linewidth=2, markersize=8, color='#2E86AB')
        plt.xlabel('Month', fontsize=12, fontweight='bold')
        plt.ylabel('Amount (₹)', fontsize=12, fontweight='bold')
        plt.title('Monthly Spending Trend', fontsize=16, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, alpha=0.3)

        # Add value labels on points
        for i, v in enumerate(data['Total']):
            plt.text(i, v + max(data['Total']) * 0.02,
                     f'₹{v:.0f}', ha='center', va='bottom', fontsize=9)

        plt.tight_layout()

        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, bbox_inches='tight', dpi=300)

        return plt

    def plot_budget_comparison(self, save_path=None):
        """Create bar chart comparing budget vs actual spending"""
        spending = self.budget_manager.get_category_spending()
        budgets = self.budget_manager.get_all_budgets()

        categories = list(budgets.keys())
        budget_values = [budgets[cat] for cat in categories]
        spent_values = [spending.get(cat, 0) for cat in categories]

        x = range(len(categories))
        width = 0.35

        plt.figure(figsize=(14, 7))

        bars1 = plt.bar([i - width/2 for i in x], budget_values,
                        width, label='Budget', color='#4CAF50', alpha=0.8)
        bars2 = plt.bar([i + width/2 for i in x], spent_values,
                        width, label='Spent', color='#FF5722', alpha=0.8)

        plt.xlabel('Category', fontsize=12, fontweight='bold')
        plt.ylabel('Amount (₹)', fontsize=12, fontweight='bold')
        plt.title('Budget vs Actual Spending',
                  fontsize=16, fontweight='bold')
        plt.xticks(x, categories, rotation=45, ha='right')
        plt.legend(fontsize=11)
        plt.grid(axis='y', alpha=0.3)

        # Add value labels
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                         f'₹{height:.0f}', ha='center',
                         va='bottom', fontsize=8)

        plt.tight_layout()

        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, bbox_inches='tight', dpi=300)

        return plt

    def plot_spending_trend(self, days=30, save_path=None):
        """Create line chart for daily spending trend"""
        data = self.analytics.get_spending_trend(days)

        if data.empty:
            print("No data to plot")
            return None

        plt.figure(figsize=(14, 6))

        plt.plot(data['Date'].astype(str), data['Total'],
                 marker='o', linewidth=2, markersize=6,
                 color='#E63946', alpha=0.8)
        plt.fill_between(range(len(data)), data['Total'],
                         alpha=0.3, color='#E63946')

        plt.xlabel('Date', fontsize=12, fontweight='bold')
        plt.ylabel('Amount (₹)', fontsize=12, fontweight='bold')
        plt.title(f'Daily Spending Trend (Last {days} Days)',
                  fontsize=16, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, alpha=0.3)

        plt.tight_layout()

        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, bbox_inches='tight', dpi=300)

        return plt

    def create_dashboard(self, save_path='reports/dashboard.png'):
        """Create a comprehensive dashboard with multiple charts"""
        plt.figure(figsize=(16, 12))

        # Pie chart
        ax1 = plt.subplot(2, 2, 1)
        data = self.analytics.get_category_totals()
        if not data.empty:
            colors = sns.color_palette('Set3', len(data))
            ax1.pie(data['Total'], labels=data['Category'],
                    autopct='%1.1f%%', startangle=90, colors=colors)
            ax1.set_title('Expenses by Category', fontweight='bold')

        # Bar chart
        ax2 = plt.subplot(2, 2, 2)
        if not data.empty:
            colors = sns.color_palette('viridis', len(data))
            ax2.bar(data['Category'], data['Total'], color=colors)
            ax2.set_xlabel('Category', fontweight='bold')
            ax2.set_ylabel('Amount (₹)', fontweight='bold')
            ax2.set_title('Total by Category', fontweight='bold')
            ax2.tick_params(axis='x', rotation=45)

        # Monthly trend
        ax3 = plt.subplot(2, 2, 3)
        monthly_data = self.analytics.get_monthly_totals()
        if not monthly_data.empty:
            ax3.plot(monthly_data['Month'], monthly_data['Total'],
                     marker='o', linewidth=2, color='#2E86AB')
            ax3.set_xlabel('Month', fontweight='bold')
            ax3.set_ylabel('Amount (₹)', fontweight='bold')
            ax3.set_title('Monthly Trend', fontweight='bold')
            ax3.tick_params(axis='x', rotation=45)
            ax3.grid(True, alpha=0.3)

        # Budget comparison
        ax4 = plt.subplot(2, 2, 4)
        spending = self.budget_manager.get_category_spending()
        budgets = self.budget_manager.get_all_budgets()
        categories = list(budgets.keys())
        budget_values = [budgets[cat] for cat in categories]
        spent_values = [spending.get(cat, 0) for cat in categories]
        x = range(len(categories))
        width = 0.35
        ax4.bar([i - width/2 for i in x], budget_values,
                width, label='Budget', color='#4CAF50', alpha=0.8)
        ax4.bar([i + width/2 for i in x], spent_values,
                width, label='Spent', color='#FF5722', alpha=0.8)
        ax4.set_xlabel('Category', fontweight='bold')
        ax4.set_ylabel('Amount (₹)', fontweight='bold')
        ax4.set_title('Budget vs Spending', fontweight='bold')
        ax4.set_xticks(x)
        ax4.set_xticklabels(categories, rotation=45, ha='right')
        ax4.legend()

        plt.suptitle('Expense Tracker Dashboard',
                     fontsize=18, fontweight='bold', y=0.995)
        plt.tight_layout()

        if save_path:
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            plt.savefig(save_path, bbox_inches='tight', dpi=300)

        return plt
