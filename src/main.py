import streamlit as st
from data_manager import DataManager
from analytics import ExpenseAnalytics
from budget_alerts import BudgetManager
from visualizations import ExpenseVisualizer
from datetime import datetime


def main():
    st.set_page_config(
        page_title="Expense Tracker",
        page_icon="💰",
        layout="wide"
    )

    # Initialize session state
    if 'data_manager' not in st.session_state:
        st.session_state.data_manager = DataManager()
    if 'analytics' not in st.session_state:
        st.session_state.analytics = ExpenseAnalytics(
            st.session_state.data_manager
        )
    if 'budget_manager' not in st.session_state:
        st.session_state.budget_manager = BudgetManager(
            st.session_state.data_manager
        )
    if 'visualizer' not in st.session_state:
        st.session_state.visualizer = ExpenseVisualizer(
            st.session_state.analytics,
            st.session_state.budget_manager
        )

    # Header
    st.title("💰 Expense Tracker with Visual Insights")
    st.markdown("---")

    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Go to",
        ["Dashboard", "Add Expense", "View Expenses",
         "Budget Settings", "Analytics", "Reports"]
    )

    if page == "Dashboard":
        show_dashboard()
    elif page == "Add Expense":
        show_add_expense()
    elif page == "View Expenses":
        show_view_expenses()
    elif page == "Budget Settings":
        show_budget_settings()
    elif page == "Analytics":
        show_analytics()
    elif page == "Reports":
        show_reports()


def show_dashboard():
    st.header("📊 Dashboard Overview")

    # Quick Stats
    stats = st.session_state.analytics.get_statistics()
    budget_summary = st.session_state.budget_manager.get_budget_summary()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Expenses", f"₹{stats['total']:.2f}")
    with col2:
        st.metric("Average Expense", f"₹{stats['average']:.2f}")
    with col3:
        st.metric("Total Budget", f"₹{budget_summary['total_budget']:.2f}")
    with col4:
        st.metric(
            "Budget Used",
            f"{budget_summary['percentage_used']:.1f}%"
        )

    st.markdown("---")

    # Budget Alerts
    st.subheader("⚠️ Budget Alerts")
    alerts = st.session_state.budget_manager.get_alerts()

    if alerts:
        for alert in alerts:
            if alert['alert_level'] == 'exceeded':
                st.error(
                    f"🚨 {alert['category']}: Exceeded budget by "
                    f"₹{abs(alert['remaining']):.2f} "
                    f"({alert['percentage']:.1f}% used)"
                )
            elif alert['alert_level'] == 'warning':
                st.warning(
                    f"⚡ {alert['category']}: {alert['percentage']:.1f}% "
                    f"used - ₹{alert['remaining']:.2f} remaining"
                )
    else:
        st.success("✅ All categories are within budget!")

    st.markdown("---")

    # Visualizations
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Expenses by Category")
        fig = st.session_state.visualizer.plot_category_pie_chart()
        if fig:
            st.pyplot(fig)
            fig.clf()

    with col2:
        st.subheader("Budget vs Spending")
        fig = st.session_state.visualizer.plot_budget_comparison()
        if fig:
            st.pyplot(fig)
            fig.clf()


def show_add_expense():
    st.header("➕ Add New Expense")

    col1, col2 = st.columns(2)

    with col1:
        date = st.date_input(
            "Date",
            value=datetime.now(),
            max_value=datetime.now()
        )
        category = st.selectbox(
            "Category",
            ["Food", "Transport", "Entertainment", "Utilities",
             "Shopping", "Healthcare", "Other"]
        )

    with col2:
        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=0.01,
            format="%.2f"
        )
        description = st.text_input("Description")

    if st.button("Add Expense", type="primary"):
        if amount > 0:
            st.session_state.data_manager.save_expense(
                date, category, amount, description
            )
            st.success("✅ Expense added successfully!")
            st.balloons()
        else:
            st.error("❌ Please enter a valid amount")

    st.markdown("---")

    # CSV Upload
    st.subheader("📤 Upload CSV")
    st.info(
        "CSV must have columns: Date, Category, Amount, Description"
    )

    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type="csv"
    )

    if uploaded_file is not None:
        success, message = st.session_state.data_manager.upload_csv(
            uploaded_file
        )
        if success:
            st.success(message)
        else:
            st.error(message)


def show_view_expenses():
    st.header("📋 View All Expenses")

    df = st.session_state.data_manager.load_expenses()

    if df.empty:
        st.info("No expenses recorded yet. Add some expenses to get started!")
        return

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:
        categories = ["All"] + list(df['Category'].unique())
        selected_category = st.selectbox("Filter by Category", categories)

    with col2:
        if not df.empty:
            min_date = df['Date'].min().date()
            max_date = df['Date'].max().date()
            start_date = st.date_input("Start Date", value=min_date)

    with col3:
        if not df.empty:
            end_date = st.date_input("End Date", value=max_date)

    # Apply filters
    filtered_df = df.copy()

    if selected_category != "All":
        filtered_df = filtered_df[
            filtered_df['Category'] == selected_category
        ]

    if not df.empty:
        filtered_df = filtered_df[
            (filtered_df['Date'].dt.date >= start_date) &
            (filtered_df['Date'].dt.date <= end_date)
        ]

    # Display data - FIXED
    st.dataframe(
        filtered_df.style.format({'Amount': '₹{:.2f}'}),
        width='stretch'
    )

    st.metric(
        "Total",
        f"₹{filtered_df['Amount'].sum():.2f}"
    )

    # Delete expense
    st.markdown("---")
    st.subheader("🗑️ Delete Expense")

    if not filtered_df.empty:
        expense_to_delete = st.selectbox(
            "Select expense to delete",
            options=filtered_df.index,
            format_func=lambda x: (
                f"{filtered_df.loc[x, 'Date'].date()} - "
                f"{filtered_df.loc[x, 'Category']} - "
                f"₹{filtered_df.loc[x, 'Amount']:.2f} - "
                f"{filtered_df.loc[x, 'Description']}"
            )
        )

        if st.button("Delete", type="secondary"):
            st.session_state.data_manager.delete_expense(expense_to_delete)
            st.success("✅ Expense deleted!")
            st.rerun()


def show_budget_settings():
    st.header("💵 Budget Settings")

    st.info(
        "Set monthly budgets for each category. "
        "You'll receive alerts when spending exceeds 80% of budget."
    )

    budgets = st.session_state.budget_manager.get_all_budgets()

    col1, col2 = st.columns(2)

    new_budgets = {}

    categories = list(budgets.keys())
    half = len(categories) // 2

    with col1:
        for category in categories[:half]:
            new_budgets[category] = st.number_input(
                f"{category} Budget (₹)",
                value=float(budgets[category]),
                min_value=0.0,
                step=10.0,
                key=f"budget_{category}"
            )

    with col2:
        for category in categories[half:]:
            new_budgets[category] = st.number_input(
                f"{category} Budget (₹)",
                value=float(budgets[category]),
                min_value=0.0,
                step=10.0,
                key=f"budget_{category}"
            )

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Save Budgets", type="primary"):
            st.session_state.budget_manager.update_budgets(new_budgets)
            st.success("✅ Budgets updated successfully!")

    with col2:
        if st.button("Reset to Defaults", type="secondary"):
            st.session_state.budget_manager.reset_budgets()
            st.success("✅ Budgets reset to defaults!")
            st.rerun()

    st.markdown("---")

    # Budget Status
    st.subheader("📊 Budget Status")
    status = st.session_state.budget_manager.check_budget_status()

    for s in status:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.write(f"**{s['category']}**")
        with col2:
            st.write(f"Budget: ₹{s['budget']:.2f}")
        with col3:
            st.write(f"Spent: ₹{s['spent']:.2f}")
        with col4:
            if s['alert_level'] == 'exceeded':
                st.error(f"{s['percentage']:.1f}% 🚨")
            elif s['alert_level'] == 'warning':
                st.warning(f"{s['percentage']:.1f}% ⚠️")
            elif s['alert_level'] == 'caution':
                st.info(f"{s['percentage']:.1f}% ℹ️")
            else:
                st.success(f"{s['percentage']:.1f}% ✅")

        st.progress(min(s['percentage'] / 100, 1.0))


def show_analytics():
    st.header("📈 Analytics & Insights")

    df = st.session_state.data_manager.load_expenses()

    if df.empty:
        st.info("No data available for analysis")
        return

    # Category Analysis
    st.subheader("Category Breakdown")
    col1, col2 = st.columns(2)

    with col1:
        fig = st.session_state.visualizer.plot_category_pie_chart()
        if fig:
            st.pyplot(fig)
            fig.clf()

    with col2:
        fig = st.session_state.visualizer.plot_category_bar_chart()
        if fig:
            st.pyplot(fig)
            fig.clf()

    st.markdown("---")

    # Trend Analysis
    st.subheader("Spending Trends")
    col1, col2 = st.columns(2)

    with col1:
        fig = st.session_state.visualizer.plot_monthly_trend()
        if fig:
            st.pyplot(fig)
            fig.clf()

    with col2:
        days = st.slider("Days to analyze", 7, 90, 30)
        fig = st.session_state.visualizer.plot_spending_trend(days)
        if fig:
            st.pyplot(fig)
            fig.clf()

    st.markdown("---")

    # Top Expenses - FIXED
    st.subheader("🔝 Top 10 Expenses")
    top_expenses = st.session_state.analytics.get_top_expenses(10)
    st.dataframe(
        top_expenses.style.format({'Amount': '₹{:.2f}'}),
        width='stretch'
    )


def show_reports():
    st.header("📄 Reports & Export")

    # Generate Dashboard
    st.subheader("📊 Generate Dashboard")
    if st.button("Create Dashboard Image", type="primary"):
        with st.spinner("Generating dashboard..."):
            fig = st.session_state.visualizer.create_dashboard()
            if fig:
                st.pyplot(fig)
                fig.clf()
                st.success("✅ Dashboard generated!")

    st.markdown("---")

    # Export to Excel
    st.subheader("📥 Export to Excel")
    if st.button("Export Report", type="primary"):
        with st.spinner("Generating Excel report..."):
            filename = st.session_state.data_manager.export_to_excel()
            st.success(f"✅ Report exported to {filename}")

            # Provide download button
            with open(filename, 'rb') as f:
                st.download_button(
                    label="Download Excel Report",
                    data=f,
                    file_name="expense_report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument"
                         ".spreadsheetml.sheet"
                )

    st.markdown("---")

    # Recommendations
    st.subheader("💡 Budget Recommendations")
    recommendations = st.session_state.budget_manager.get_recommendations()
    for rec in recommendations:
        if "⚠️" in rec:
            st.error(rec)
        elif "⚡" in rec:
            st.warning(rec)
        else:
            st.success(rec)


if __name__ == "__main__":
    main()
