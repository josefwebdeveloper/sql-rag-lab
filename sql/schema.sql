-- Small CRM used by every lesson. Lesson 2 migration 001 mirrors this file.

CREATE TABLE customers (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL,
    email text NOT NULL UNIQUE,
    company text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE deals (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL REFERENCES customers (id),
    title text NOT NULL,
    amount numeric(12, 2) NOT NULL CHECK (amount >= 0),
    stage text NOT NULL CHECK (stage IN ('lead', 'qualified', 'proposal', 'won', 'lost')),
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE notes (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL REFERENCES customers (id),
    deal_id bigint REFERENCES deals (id),
    body text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);
