import pandas as pd
import os


class DataManager:
    def __init__(self, data_file='data/expenses.csv'):
        self.data_file = data_file
        self.ensure_data_file()

    def ensure_data_file(self):
        """Create data directory and file if they don't exist"""
        os.makedirs('data', exist_ok=True)
        if not os.path.exists(self.data_file):
            df = pd.DataFrame(
                columns=['Date', 'Category', 'Amount', 'Description']
            )
            df.to_csv(self.data_file, index=False)

    def load_expenses(self):
        """Load expenses from CSV file"""
        try:
            df = pd.read_csv(self.data_file)
            if df.empty:
                return pd.DataFrame(
                    columns=['Date', 'Category', 'Amount', 'Description']
                )
            # Clean data
            df['Date'] = pd.to_datetime(df['Date'])
            df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce')
            df = df.dropna(subset=['Amount'])
            return df
        except Exception as e:
            print(f"Error loading expenses: {e}")
            return pd.DataFrame(
                columns=['Date', 'Category', 'Amount', 'Description']
            )

    def save_expense(self, date, category, amount, description):
        """Add a new expense"""
        df = self.load_expenses()
        new_expense = pd.DataFrame({
            'Date': [date],
            'Category': [category],
            'Amount': [float(amount)],
            'Description': [description]
        })
        df = pd.concat([df, new_expense], ignore_index=True)
        df.to_csv(self.data_file, index=False)
        return True

    def delete_expense(self, index):
        """Delete an expense by index"""
        df = self.load_expenses()
        df = df.drop(index)
        df.to_csv(self.data_file, index=False)
        return True

    def upload_csv(self, uploaded_file):
        """Upload and merge expenses from CSV"""
        try:
            new_df = pd.read_csv(uploaded_file)
            # Validate columns
            required_cols = ['Date', 'Category', 'Amount', 'Description']
            if not all(col in new_df.columns for col in required_cols):
                return (False, "CSV must have columns: Date, Category, "
                        "Amount, Description")

            # Clean new data
            new_df['Date'] = pd.to_datetime(new_df['Date'])
            new_df['Amount'] = pd.to_numeric(
                new_df['Amount'], errors='coerce'
            )
            new_df = new_df.dropna(subset=['Amount'])

            # Merge with existing data - FIXED
            existing_df = self.load_expenses()
            if not existing_df.empty:
                combined_df = pd.concat([existing_df, new_df],
                                        ignore_index=True)
            else:
                combined_df = new_df

            combined_df = combined_df.drop_duplicates()
            combined_df.to_csv(self.data_file, index=False)

            return True, f"Successfully uploaded {len(new_df)} expenses"
        except Exception as e:
            return False, f"Error uploading CSV: {str(e)}"

    def export_to_excel(self, filename='reports/expense_report.xlsx'):
        """Export expenses to Excel"""
        os.makedirs('reports', exist_ok=True)
        df = self.load_expenses()

        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Main expense sheet
            df.to_excel(writer, sheet_name='All Expenses', index=False)

            # Summary by category
            category_summary = df.groupby('Category')['Amount'].agg(
                ['sum', 'count', 'mean']
            )
            category_summary.to_excel(writer, sheet_name='Category Summary')

            # Monthly summary
            df['Month'] = df['Date'].dt.to_period('M')
            monthly_summary = df.groupby('Month')['Amount'].sum()
            monthly_summary.to_excel(writer, sheet_name='Monthly Summary')

        return filename
