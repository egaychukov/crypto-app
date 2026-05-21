CREATE TABLE IF NOT EXISTS coins_by_max_cap (
    id            VARCHAR PRIMARY KEY,
    code          VARCHAR          NOT NULL,
    name          VARCHAR          NOT NULL,
    current_price DOUBLE PRECISION NOT NULL,
    market_cap    DOUBLE PRECISION NOT NULL,
    last_updated  TIMESTAMP        NOT NULL,
    etl_processed TIMESTAMP        NOT NULL
);
