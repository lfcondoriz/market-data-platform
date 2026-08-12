from pybit.unified_trading import HTTP


session = HTTP(testnet=False)


def extract_instruments(
    category: str,
    symbol_type: str | None = None,
) -> list[dict]:
    instruments = []
    cursor = None

    while True:
        params = {
            "category": category,
            "limit": 1000,
        }

        if symbol_type:
            params["symbolType"] = symbol_type

        if cursor:
            params["cursor"] = cursor

        response = session.get_instruments_info(**params)

        if response["retCode"] != 0:
            raise RuntimeError(response["retMsg"])

        result = response["result"]
        instruments.extend(result["list"])

        cursor = result.get("nextPageCursor")

        if not cursor:
            break

    return instruments


def extract_funding_page(
    symbol: str,
    category: str,
    end_time: int | None = None,
) -> list[dict]:
    params = {
        "category": category,
        "symbol": symbol,
        "limit": 200,
    }

    if end_time is not None:
        params["endTime"] = end_time

    response = session.get_funding_rate_history(**params)

    if response["retCode"] != 0:
        raise RuntimeError(response["retMsg"])

    return response["result"]["list"]