-- CREATRE CUSTOMERS TABLE

CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR (100) NOT NULL,
    email VARCHAR (255) NOT NULL UNIQUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- CREATE RECIPIENTS TABLE
CREATE TABLE recipients (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    name VARCHAR (100) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_recipient_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(id)
);

-- CREATE TRANSFERS TABLE

CREATE TABLE transfers (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    recipient_id INTEGER NOT NULL,

    amount NUMERIC(10,2) NOT NULL,
    fee NUMERIC(10,2) NOT NULL,
    total NUMERIC(10,2) NOT NULL,

    status VARCHAR (20) NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_transfer_customer
        FOREIGN KEY (customer_id)
        REFERENCES customers(id),


    CONSTRAINT fk_transfer_recipient
        FOREIGN KEY (recipient_id)
        REFERENCES recipients(id),

    CONSTRAINT valid_status
        CHECK (status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')),


    CONSTRAINT valid_amount
        CHECK(amount >=10 AND amount <=1000)

);


-- SEED DATA- --------------------------------------------
-- 1. CUSTOMERS
-- --------------------------------------------

INSERT INTO customers (id, name, email)
VALUES
    (1, 'Tendai Moyo', 'tendai.moyo@example.com'),
    (2, 'Rudo Ncube', 'rudo.ncube@example.com'),
    (3, 'Tatenda Dube', 'tatenda.dube@example.com');


-- --------------------------------------------
-- 2. RECIPIENTS
-- --------------------------------------------

INSERT INTO recipients (id, customer_id, name)
VALUES
    (1, 1, 'John Banda'),
    (2, 1, 'Mary Phiri'),
    (3, 2, 'Peter Mwale'),
    (4, 2, 'Grace Tembo');


-- --------------------------------------------
-- 3. TRANSFERS
-- --------------------------------------------
-- Fee = MAX(amount * 3%, 2.00)
-- Total = amount + fee
--
-- Customer 3 intentionally has no transfers.
-- This lets you test:
-- "customers who have never made a transfer"
-- --------------------------------------------

INSERT INTO transfers
    (id, customer_id, recipient_id, amount, fee, total, status, created_at)
VALUES

    -- Customer 1
    (1, 1, 1, 100.00, 3.00, 103.00,
        'PENDING', CURRENT_TIMESTAMP - INTERVAL '2 hours'),

    (2, 1, 2, 50.00, 2.00, 52.00,
        'PAID', CURRENT_TIMESTAMP - INTERVAL '1 day'),

    (3, 1, 1, 200.00, 6.00, 206.00,
        'PAID', CURRENT_TIMESTAMP - INTERVAL '3 days'),

    (4, 1, 2, 20.00, 2.00, 22.00,
        'FAILED', CURRENT_TIMESTAMP - INTERVAL '5 days'),

    (5, 1, 1, 500.00, 15.00, 515.00,
        'CANCELLED', CURRENT_TIMESTAMP - INTERVAL '10 days'),


    -- Customer 2
    (6, 2, 3, 1000.00, 30.00, 1030.00,
        'PAID', CURRENT_TIMESTAMP - INTERVAL '2 days'),

    (7, 2, 4, 75.00, 2.25, 77.25,
        'PENDING', CURRENT_TIMESTAMP - INTERVAL '3 hours'),

    (8, 2, 3, 10.00, 2.00, 12.00,
        'FAILED', CURRENT_TIMESTAMP - INTERVAL '7 days'),

    (9, 2, 4, 300.00, 9.00, 309.00,
        'PAID', CURRENT_TIMESTAMP - INTERVAL '15 days'),

    (10, 2, 3, 150.00, 4.50, 154.50,
        'PENDING', CURRENT_TIMESTAMP - INTERVAL '30 minutes');

SELECT setval(pg_get_serial_sequence('customers', 'id'), (SELECT MAX(id) FROM customers));
SELECT setval(pg_get_serial_sequence('recipients', 'id'), (SELECT MAX(id) FROM recipients));
SELECT setval(pg_get_serial_sequence('transfers', 'id'), (SELECT MAX(id) FROM transfers));