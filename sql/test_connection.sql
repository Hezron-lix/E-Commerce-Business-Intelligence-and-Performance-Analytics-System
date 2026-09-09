-- sql/test_connection.sql
-- Week 1 Day 3 AM — Power BI Connector Smoke Test
-- Creates a minimal test_connection table with two known rows.
-- Pass condition: SUM(value) = 300.0 in a Power BI card visual.
-- After the manual Power BI test, run: DROP TABLE IF EXISTS test_connection;

DROP TABLE IF EXISTS test_connection;

CREATE TABLE test_connection (
    id    INTEGER PRIMARY KEY,
    label TEXT    NOT NULL,
    value REAL    NOT NULL
);

INSERT INTO test_connection (id, label, value) VALUES (1, 'test_row_a', 100.0);
INSERT INTO test_connection (id, label, value) VALUES (2, 'test_row_b', 200.0);
