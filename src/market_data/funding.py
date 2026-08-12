from pybit.unified_trading import HTTP

from market_data.database import get_connection


session = HTTP(testnet=False)


def extract_latest_funding(
    symbol: str,
    category: str = "linear",
) -> list[dict]:
    response = session.get_funding_rate_history(
        category=category,
        symbol=symbol,
        limit=200,
    )

    if response["retCode"] != 0:
        raise RuntimeError(response["retMsg"])

    return response["result"]["list"]

def load_funding_rates(rows: list[dict]) -> int:
    values = [
        (
            row["symbol"],
            row["fundingRate"],
            int(row["fundingRateTimestamp"]),
        )
        for row in rows
    ]

    sql = """
        INSERT INTO funding_rates (
            symbol,
            funding_rate,
            funding_timestamp
        )
        VALUES (%s, %s, %s)
        ON CONFLICT (symbol, funding_timestamp)
        DO NOTHING
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(sql, values)

    return len(values)

def extract_funding_history(
    symbol: str,
    category: str = "linear",
) -> list[dict]:
    all_rows = []
    end_time = None

    while True:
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

        rows = response["result"]["list"]

        if not rows:
            break

        all_rows.extend(rows)

        oldest_timestamp = min(
            int(row["fundingRateTimestamp"])
            for row in rows
        )

        end_time = oldest_timestamp - 1

        print(
            f"{symbol}: descargados {len(all_rows)}, "
            f"último timestamp: {oldest_timestamp}"
        )

        if len(rows) < 200:
            break

    return all_rows

def get_latest_funding_timestamp(symbol: str) -> int | None:
    sql = """
        SELECT MAX(funding_timestamp)
        FROM funding_rates
        WHERE symbol = %s
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, (symbol,))
            result = cursor.fetchone()

    return result[0] if result else None

def extract_new_funding(
    symbol: str,
    category: str = "linear",
) -> list:
    latest_timestamp = get_latest_funding_timestamp(symbol)

    response = session.get_funding_rate_history(
        category=category,
        symbol=symbol,
        limit=200,
    )

    if response["retCode"] != 0:
        raise RuntimeError(response["retMsg"])

    rows = response["result"]["list"]

    if latest_timestamp is None:
        return rows

    return [
        row
        for row in rows
        if int(row["fundingRateTimestamp"]) > latest_timestamp
    ]

def get_symbols_by_type(symbol_type: str) -> list[str]:
    sql = """
        SELECT symbol
        FROM instruments
        WHERE symbol_type = %s
        ORDER BY symbol
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, (symbol_type,))
            rows = cursor.fetchall()

    return [row[0] for row in rows]