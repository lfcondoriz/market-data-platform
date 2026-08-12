from market_data.database import get_connection


def load_instruments(instruments: list[dict], category: str) -> int:
    rows = [
        (
            instrument["symbol"],
            category,
            instrument.get("symbolType") or "unknown",
        )
        for instrument in instruments
    ]

    sql = """
        INSERT INTO instruments (symbol, category, symbol_type)
        VALUES (%s, %s, %s)
        ON CONFLICT (symbol)
        DO UPDATE SET
            category = EXCLUDED.category,
            symbol_type = EXCLUDED.symbol_type
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.executemany(sql, rows)

    return len(rows)


def get_symbols_by_type(symbol_type: str) -> list[tuple[str, str]]:
    sql = """
        SELECT symbol, category
        FROM instruments
        WHERE symbol_type = %s
        ORDER BY symbol
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(sql, (symbol_type,))
            return cursor.fetchall()