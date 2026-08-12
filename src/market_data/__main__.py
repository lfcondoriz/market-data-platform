import time

from market_data.bybit_api import extract_instruments
from market_data.funding import (
    extract_funding_history,
    extract_new_funding,
    get_latest_funding_timestamp,
    load_funding_rates,
)
from market_data.instruments import (
    get_symbols_by_type,
    load_instruments,
)


def main():
    symbol_type = "stock"
    category = "linear"

    instruments = extract_instruments(
        category=category,
        symbol_type=symbol_type,
    )

    loaded = load_instruments(instruments, category)

    print(f"Instrumentos actualizados: {loaded}")

    symbols = get_symbols_by_type(symbol_type)

    for position, (symbol, symbol_category) in enumerate(symbols, start=1):
        try:
            latest = get_latest_funding_timestamp(symbol)

            if latest is None:
                print(f"[{position}/{len(symbols)}] {symbol}: histórico")
                rows = extract_funding_history(symbol, symbol_category)
            else:
                print(f"[{position}/{len(symbols)}] {symbol}: actualización")
                rows = extract_new_funding(symbol, symbol_category)

            if not rows:
                print(f"{symbol}: sin registros nuevos")
                continue

            load_funding_rates(rows)
            print(f"{symbol}: {len(rows)} registros procesados")

            time.sleep(0.1)

        except Exception as error:
            print(f"{symbol}: ERROR: {error}")


if __name__ == "__main__":
    main()