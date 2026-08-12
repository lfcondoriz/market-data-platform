CREATE TABLE IF NOT EXISTS instruments (
    symbol TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    symbol_type TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS funding_rates (
    symbol TEXT NOT NULL,
    funding_rate NUMERIC(30, 18) NOT NULL,
    funding_timestamp BIGINT NOT NULL,

    PRIMARY KEY (symbol, funding_timestamp),

    FOREIGN KEY (symbol)
        REFERENCES instruments(symbol)
);