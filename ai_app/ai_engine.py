import os
import json

from datetime import date, timedelta
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from prepare_data import prepare_business_data, convert_decimal


# Load environment variables
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)


# Get selected month and previous month data
def get_monthly_report_data(selected_month):

    data = prepare_business_data()

    first_day = date.fromisoformat(selected_month + "-01")

    previous_month = (
        first_day - timedelta(days=1)
    ).strftime("%Y-%m")

    monthly_data = {
        row["month"]: row
        for row in data["monthly_performance"]
    }

    if selected_month not in monthly_data:
        raise ValueError(
            f"No data available for {selected_month}"
        )

    current = monthly_data[selected_month].copy()

    if previous_month not in monthly_data:
        current["previous_month_revenue"] = None
        current["revenue_change"] = None
        current["mom_growth_pct"] = None

    categories = data["category_performance"]

    previous_sales = {
        row["category"]: row["revenue"]
        for row in categories
        if row["month"] == previous_month
    }

    comparison = []

    for row in categories:

        if row["month"] != selected_month:
            continue

        previous = previous_sales.get(row["category"])

        revenue_change = (
            row["revenue"] - previous
            if previous is not None
            else None
        )

        comparison.append({
            "category": row["category"],
            "revenue": row["revenue"],
            "profit": row["profit"],
            "previous_revenue": previous,
            "revenue_change": revenue_change
        })

    return {
        "business_name": "RevenueIQ",
        "currency": "INR",
        "selected_month": selected_month,
        "monthly_performance": current,
        "category_comparison": comparison
    }


# Format Indian currency
def format_currency(value):

    if value is None:
        return "N/A"

    sign = "-" if value < 0 else ""

    return f"{sign}₹{abs(value):,.2f}".removesuffix(".00")


# Prepare accurate financial figures
def format_financials(data):

    month = data["monthly_performance"]

    growth = month["mom_growth_pct"]

    growth_text = (
        f"{growth:.2f}%"
        if growth is not None
        else "N/A"
    )

    revenue = format_currency(month["revenue"])
    profit = format_currency(month["profit"])

    previous_revenue = format_currency(
        month["previous_month_revenue"]
    )

    revenue_change = format_currency(
        month["revenue_change"]
    )

    report = f"""
## Revenue and Profit Performance

- **Total Revenue:** {revenue}
- **Total Profit:** {profit}
- **Previous Month Revenue:** {previous_revenue}
- **Revenue Change:** {revenue_change}
- **MoM Growth:** {growth_text}

## Category Performance

| Category | Revenue | Profit | Revenue Change |
|---|---:|---:|---:|
"""

    for row in data["category_comparison"]:

        category = row["category"]
        category_revenue = format_currency(row["revenue"])
        category_profit = format_currency(row["profit"])
        category_change = format_currency(
            row["revenue_change"]
        )

        report += (
            f"| {category} | {category_revenue} | "
            f"{category_profit} | {category_change} |\n"
        )

    return report


# Generate AI business report
def generate_report(selected_month):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing from the .env file."
        )

    client = Groq(api_key=api_key)

    data = get_monthly_report_data(selected_month)

    business_json = json.dumps(
        data,
        indent=4,
        default=convert_decimal,
        allow_nan=False
    )

    prompt = """
You are a senior business data analyst working for
RevenueIQ, an Indian e-commerce analytics project.

Analyse the supplied business data and generate a
professional monthly business report.

Follow these rules strictly.

1. Use only the supplied JSON data.
2. Do not invent numbers or business reasons.
3. Use Indian Rupees (₹) for currency.
4. Do not calculate additional financial metrics.
5. Do not compare profit with previous month profit
   because previous month profit is not supplied.
6. Do not make claims about profit margin trends.
7. Treat null values as unavailable information.
8. Identify the category contributing the largest
   revenue decline or increase when available.
9. Give practical business recommendations.
10. Clearly distinguish observations from possible causes.
11. Use simple professional English.
12. Do not generate tables.
13. Keep the analysis within 150 words.
14. Avoid repeating the same information.
15. If previous month data is unavailable, avoid
    month-over-month comparisons.

Return exactly the following three Markdown headings
in the given order.

## Executive Summary

Provide a short summary of the selected month's
business performance.

## Key Business Findings

Provide three meaningful business observations
supported by the supplied data.

## Recommended Actions

Provide three practical recommendations connected
to the business findings.
"""

    response = client.chat.completions.create(

        model="openai/gpt-oss-20b",

        messages=[
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": business_json
            }
        ]
    )

    ai_analysis = response.choices[0].message.content

    if not ai_analysis or not ai_analysis.strip():
        raise RuntimeError(
            "AI returned an empty response."
        )

    financial_report = format_financials(data)

    summary, heading, remaining = ai_analysis.partition(
        "## Key Business Findings"
    )

    if heading:

        final_report = (
            summary.strip()
            + "\n\n"
            + financial_report
            + "\n\n"
            + heading
            + remaining
        )

    else:

        final_report = (
            financial_report
            + "\n\n"
            + ai_analysis.strip()
        )

    return final_report


# Test AI report generation
if __name__ == "__main__":

    selected_month = "2019-02"

    print("RevenueIQ - AI Business Report")
    print("-" * 50)
    print(f"Selected Month: {selected_month}")
    print("-" * 50)

    try:

        report = generate_report(selected_month)

        print(report)

    except Exception as error:

        print(f"Error: {error}")