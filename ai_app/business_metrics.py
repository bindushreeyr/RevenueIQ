from db_connection import get_connection


# 1. Reusable SQL execution function
def execute_query(query, params=None):

    connection = get_connection()

    try:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()

    finally:
        connection.close()


# 2. Overall business performance
def get_overall_metrics():

    query = """
        SELECT
            SUM(amount) AS total_revenue,
            SUM(profit) AS total_profit,

            ROUND(
                SUM(profit) / NULLIF(SUM(amount), 0) * 100, 2
            ) AS profit_margin,

            COUNT(DISTINCT order_id) AS total_orders,

            ROUND(
                SUM(amount) /
                NULLIF(COUNT(DISTINCT order_id), 0), 2
            ) AS average_order_value

        FROM order_details;
    """

    return execute_query(query)[0]


# 3. Monthly revenue and growth analysis
def get_monthly_performance():

    query = """
        WITH monthly_sales AS (
            SELECT
                DATE_FORMAT(o.order_date, '%Y-%m') AS month,
                SUM(d.amount) AS revenue,
                SUM(d.profit) AS profit

            FROM orders o

            JOIN order_details d
                ON o.order_id = d.order_id

            GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
        ),

        monthly_comparison AS (
            SELECT
                month,
                revenue,
                profit,

                LAG(revenue) OVER (
                    ORDER BY month
                ) AS previous_month_revenue

            FROM monthly_sales
        )

        SELECT
            month,
            revenue,
            profit,
            previous_month_revenue,

            revenue - previous_month_revenue
                AS revenue_change,

            ROUND(
                (revenue - previous_month_revenue)
                / NULLIF(previous_month_revenue, 0)
                * 100, 2
            ) AS mom_growth_pct

        FROM monthly_comparison
        ORDER BY month;
    """

    return execute_query(query)


# 4. Category-wise business performance
def get_category_performance():

    query = """
        SELECT
            DATE_FORMAT(o.order_date, '%Y-%m') AS month,
            d.category,
            SUM(d.amount) AS revenue,
            SUM(d.profit) AS profit

        FROM orders o

        JOIN order_details d
            ON o.order_id = d.order_id

        GROUP BY
            DATE_FORMAT(o.order_date, '%Y-%m'),
            d.category

        ORDER BY month, d.category;
    """

    return execute_query(query)


# 5. Test and display results
if __name__ == "__main__":

    # Overall performance
    print("\nRevenueIQ - Overall Business Metrics")
    print("-" * 50)

    metrics = get_overall_metrics()

    for key, value in metrics.items():
        print(f"{key}: {value}")

    # Monthly performance
    print("\nMonthly Performance")
    print("-" * 50)

    monthly_data = get_monthly_performance()

    for row in monthly_data:
        print(row)

    # Category performance
    print("\nCategory Performance")
    print("-" * 50)

    category_data = get_category_performance()

    for row in category_data:
        print(row)

    # Validation summary
    print("\nData Extraction Summary")
    print("-" * 50)

    print(f"Overall KPIs: {len(metrics)}")
    print(f"Monthly records: {len(monthly_data)}")
    print(f"Category records: {len(category_data)}")