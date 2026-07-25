from datetime import date


def safe_payload(**overrides):
    record = {
        "product_code": "P_A1B2C3D4",
        "marketplace": "US",
        "report_date": str(date.today()),
        "ad_spend": 1.0,
        "ad_sales": 2.0,
        "acos": 0.5,
        "ctr": 0.1,
        "conversion_rate": 0.2,
        "inventory_status": "normal",
        "available_days": 20.0,
        "profit_index": 80,
        "profit_trend": "stable",
    }
    response = {"request_id": "REQ-test-1", "status": "success", "data": [record]}
    response.update(overrides)
    return response
