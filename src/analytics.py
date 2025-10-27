import pandas as pd
from datetime import datetime, timedelta


class ExpenseAnalytics:
    def __init__(self, data_manager):
        self.data_manager = data_manager

    def get_total_expenses(self):
        """Calculate total expenses"""
        df = self.data_manager.load_expenses()
        return df['Amount'].sum() if not df.empty else 0

    def get_category_totals(self):
        """Group expenses by category and return totals"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return pd.DataFrame(columns=['Category', 'Total'])

        category_totals = df.groupby('Category')['Amount'].sum()
        category_totals = category_totals.reset_index()
        category_totals.columns = ['Category', 'Total']
        return category_totals.sort_values('Total', ascending=False)

    def get_monthly_totals(self):
        """Group expenses by month and return totals"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return pd.DataFrame(columns=['Month', 'Total'])

        df['Month'] = df['Date'].dt.to_period('M').astype(str)
        monthly_totals = df.groupby('Month')['Amount'].sum()
        monthly_totals = monthly_totals.reset_index()
        monthly_totals.columns = ['Month', 'Total']
        return monthly_totals

    def get_daily_totals(self):
        """Group expenses by date and return totals"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return pd.DataFrame(columns=['Date', 'Total'])

        daily_totals = df.groupby('Date')['Amount'].sum()
        daily_totals = daily_totals.reset_index()
        daily_totals.columns = ['Date', 'Total']
        return daily_totals

    def get_statistics(self):
        """Calculate various statistics"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return {
                'total': 0,
                'average': 0,
                'max': 0,
                'min': 0,
                'count': 0
            }

        return {
            'total': df['Amount'].sum(),
            'average': df['Amount'].mean(),
            'max': df['Amount'].max(),
            'min': df['Amount'].min(),
            'count': len(df)
        }

    def get_date_range_expenses(self, start_date, end_date):
        """Get expenses within a date range"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return pd.DataFrame(
                columns=['Date', 'Category', 'Amount', 'Description']
            )

        mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
        return df[mask]

    def get_current_month_expenses(self):
        """Get expenses for current month"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return pd.DataFrame(
                    columns=['Date', 'Category', 'Amount', 'Description'])

        current_month = datetime.now().month
        current_year = datetime.now().year
        mask = (df['Date'].dt.month == current_month) & \
               (df['Date'].dt.year == current_year)
        return df[mask]

    def get_top_expenses(self, n=5):
        """Get top N highest expenses"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return pd.DataFrame(
                columns=['Date', 'Category', 'Amount', 'Description']
            )

        return df.nlargest(n, 'Amount')

    def get_category_percentage(self):
        """Calculate percentage of total for each category"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return pd.DataFrame(columns=['Category', 'Percentage'])

        total = df['Amount'].sum()
        category_totals = df.groupby('Category')['Amount'].sum()
        category_pct = (category_totals / total * 100).round(2)
        category_pct = category_pct.reset_index()
        category_pct.columns = ['Category', 'Percentage']
        return category_pct.sort_values('Percentage', ascending=False)

    def get_spending_trend(self, days=30):
        """Get spending trend for last N days"""
        df = self.data_manager.load_expenses()
        if df.empty:
            return pd.DataFrame(columns=['Date', 'Total'])

        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)

        mask = (df['Date'] >= start_date) & (df['Date'] <= end_date)
        filtered_df = df[mask]

        if filtered_df.empty:
            return pd.DataFrame(columns=['Date', 'Total'])

        daily_totals = filtered_df.groupby('Date')['Amount'].sum()
        daily_totals = daily_totals.reset_index()
        daily_totals.columns = ['Date', 'Total']
        return daily_totals
