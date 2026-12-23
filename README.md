# RevenueIQ — AI-Powered Revenue & Profitability Analytics

**Which categories contributed most to the February 2019 revenue decline, and what should an analyst check next?**

Revenue fell by **₹23,015 (37.46%)** from January to February. Electronics accounted for **61.4%** of the decline. RevenueIQ combines MySQL analysis, a Power BI dashboard and a Streamlit app to explore monthly changes and prioritise follow-up questions.

![Power BI executive overview showing sales targets, category mix, states and subcategory profit](screenshots/executive_overview.png)

## FY 2018–19 at a glance

The analysis covers April 2018 through March 2019 for an Indian e-commerce dataset. All monetary values are in Indian rupees.

| Revenue | Profit | Profit margin | Orders | Average order value |
|---:|---:|---:|---:|---:|
| ₹4,31,502 | ₹23,955 | 5.55% | 500 | ₹863.00 |

## Investigating the February decline

| Category | January 2019 | February 2019 | Revenue change | Share of decline |
|---|---:|---:|---:|---:|
| Electronics | ₹26,716 | ₹12,593 | −₹14,123 | 61.4% |
| Furniture | ₹21,257 | ₹16,262 | −₹4,995 | 21.7% |
| Clothing | ₹13,466 | ₹9,569 | −₹3,897 | 16.9% |
| **Total** | **₹61,439** | **₹38,424** | **−₹23,015** | **100%** |

Electronics contributed ₹14,123 of the ₹23,015 drop. Within Electronics, printer revenue fell from ₹10,867 to ₹2,035. That ₹8,832 reduction explains **62.5% of the Electronics decline**.

The next step is to compare printer units sold and average selling price, then check which states recorded the largest reductions. The sales data alone cannot establish whether stock availability, pricing or another factor caused the decline.

![Power BI revenue diagnostics with monthly growth, category comparison and loss-making states](screenshots/revenue_diagnostics.png)

## Streamlit application

![RevenueIQ monthly analysis with KPI cards, charts, category table and AI-prioritised checks](screenshots/ai_application.png)

Choose a month to compare category revenue, review profit or loss and inspect the underlying figures. **Generate AI report** asks a language model through Groq to rank categories and select a follow-up check for each. **Download report** saves the findings and checks as a Markdown file.

- MySQL and Python calculate the financial results. Python also builds the factual findings.
- The app sends monthly and category aggregates and a list of possible checks to Groq. It validates the returned category names and option numbers and replaces duplicate checks with unused options.
- The recommendations are questions to investigate. The model does not determine the root cause of a sales change.

## Dataset

**Source:** [E-Commerce Data – Kaggle](https://www.kaggle.com/datasets/benroshan/ecommerce-data)

**Domain:** Indian E-Commerce and Retail Analytics  
**Time Period:** April 2018 – March 2019  
**Currency:** Indian Rupees (INR)

| Dataset | Records after cleaning | Description |
|---------|------------------------|-------------|
| List of Orders | 500 | Customer and order information |
| Order Details | 1,500 | Product-level sales and profitability |
| Sales Target | 36 | Monthly category-wise sales targets |

The dataset was cleaned and transformed using Python
and Pandas before loading into MySQL for analysis.

## Data preparation and model

The three source files are List of Orders.csv, Order Details.csv and Sales target.csv. The cleaning notebook removes 60 empty order rows and converts the order and target dates.

| Cleaned file | Rows | What one row represents |
|---|---:|---|
| `data_cleaned/orders.csv` | 500 | One order |
| `data_cleaned/details.csv` | 1,500 | One order line |
| `data_cleaned/targets.csv` | 36 | One category’s monthly sales target |

Power BI links orders to order details through the order ID. Shared date and category dimensions let the report compare sales with monthly targets without repeating targets for each order line. Targets are defined by month and category, so the dataset cannot support a state-level target comparison.

![Power BI relationships between Orders, OrderDetails, SalesTargets, DimDate and DimCategory](screenshots/data_model.png)

## SQL analysis and validation

The monthly query joins orders to order details, groups sales by month and uses `LAG()` to retrieve the previous month’s revenue. The first month has no prior comparison. `NULLIF()` prevents division by zero when calculating growth.

![MySQL monthly revenue analysis and query results](screenshots/sql_analysis.png)

| Check | Expected result |
|---|---|
| Count distinct order IDs instead of counting order lines | 500 orders |
| Divide total profit by total revenue | 5.55% annual profit margin |
| Select April 2018 | Previous revenue and monthly growth are unavailable |
| Select May 2018 | All three categories lost money. Clothing had the smallest loss at ₹267 |
| Select February 2019 | ₹38,424 revenue, ₹5,917 profit and 15.40% profit margin |

## Run locally

Use Python, MySQL 8 or later and Power BI Desktop. Run the PowerShell commands from the RevenueIQ project folder.

### 1. Set up Python

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install streamlit plotly groq mysql-connector-python python-dotenv pandas
```

If the project already has a virtual environment, skip the first command.

### 2. Prepare MySQL

Run `sql/01_database_setup.sql` in MySQL Workbench. If the tables are empty, import the cleaned CSVs into `orders`, `order_details` and `sales_targets` in that order. Map CSV columns to their matching database fields. Check the row counts above before continuing.

Create a local `.env` file at the project root. Match the variable names to `ai_app/db_connection.py`. Use a database account with read access for the app. Keep credentials out of Git and include `.env` in the root `.gitignore`.

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=revenueiq
GROQ_API_KEY=your_groq_api_key
```

### 3. Verify the data and launch the app

```powershell
python ai_app/db_connection.py
python ai_app/business_metrics.py
python -m streamlit run ai_app/app.py
```

Open [the local app](http://localhost:8501). Select February 2019 and compare the results with the validation table. A Groq API key is needed to generate the prioritised checks.

### 4. Explore the Power BI report

Open `dashboard/RevenueIQ.pbix` in Power BI Desktop. Start with **Executive Overview**, then use **Revenue Diagnostics** to explore the monthly changes. Update the data source settings for your local environment before refreshing.
