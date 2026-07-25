from datetime import date


def campaign_response_payload(**overrides):
    record = {
        "campaign_name": "Demo Campaign",
        "marketplace": "US",
        "report_date": str(date.today()),
        "ad_spend": 1.0,
        "ad_sales": 2.0,
        "acos": 0.5,
        "owner_code": "OWNER_A1B2C3D4",
        "shop_code": "SHOP_A1B2C3D4",
    }
    response = {"request_id": "REQ-test-1", "status": "success", "data": [record]}
    response.update(overrides)
    return response


def keyword_response_payload(**overrides):
    record = {
        "keyword": "demo-keyword",
        "campaign_name": "Demo Campaign",
        "marketplace": "US",
        "report_date": str(date.today()),
        "ad_spend": 1.0,
        "ad_sales": 2.0,
        "clicks": 10,
        "shop_code": "SHOP_A1B2C3D4",
    }
    response = {"request_id": "REQ-test-2", "status": "success", "data": [record]}
    response.update(overrides)
    return response


def targeting_response_payload(**overrides):
    record = {
        "targeting": "demo-targeting",
        "campaign_name": "Demo Campaign",
        "marketplace": "US",
        "report_date": str(date.today()),
        "ad_spend": 1.0,
        "ad_sales": 2.0,
        "orders": 2,
        "shop_code": "SHOP_A1B2C3D4",
    }
    response = {"request_id": "REQ-test-3", "status": "success", "data": [record]}
    response.update(overrides)
    return response
