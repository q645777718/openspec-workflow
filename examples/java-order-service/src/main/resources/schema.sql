CREATE TABLE IF NOT EXISTS orders (
    order_id   VARCHAR(64) PRIMARY KEY,
    tenant_id  VARCHAR(64) NOT NULL,
    status     VARCHAR(32) NOT NULL,
    version    INT NOT NULL,
    updated_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS processed_events (
    event_id     VARCHAR(128) PRIMARY KEY,
    order_id     VARCHAR(64) NOT NULL,
    processed_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS audit (
    id         BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id   VARCHAR(64) NOT NULL,
    action     VARCHAR(32) NOT NULL,
    detail     VARCHAR(512),
    created_at TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS delivery_log (
    id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    event_id    VARCHAR(128) NOT NULL,
    order_id    VARCHAR(64) NOT NULL,
    received_at TIMESTAMP NOT NULL
);
