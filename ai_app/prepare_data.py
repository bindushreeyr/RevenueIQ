import json
from decimal import Decimal

from business_metrics import (
    get_overall_metrics,
    get_monthly_performance,
    get_category_performance
)


# Convert MySQL Decimal values into JSON numbers
def convert_decimal(value):
    if isinstance(value, Decimal):
        return float(value)

    raise TypeError(f"Unsupported type: {type(value)}")


# Prepare business data for AI
def prepare_business_data():

    business_data = {
        "business_name": "RevenueIQ",
        "financial_year": "2018-2019",
        "currency": "INR",
        "overall_metrics": get_overall_metrics(),
        "monthly_performance": get_monthly_performance(),
        "category_performance": get_category_performance()
    }

    return business_data


# Convert business data into JSON
def get_business_json():

    data = prepare_business_data()

    return json.dumps(
        data,
        default=convert_decimal,
        indent=4
    )


# Test JSON conversion
if __name__ == "__main__":

    business_json = get_business_json()

    print(business_json)

    print("\nJSON Data Prepared Successfully!")