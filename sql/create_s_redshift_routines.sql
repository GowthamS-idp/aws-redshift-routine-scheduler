-- Table: idp_stats.s_redshift_routines
-- This table stores the schedule configuration for Redshift stored procedures.
-- The Lambda reads active rows (status_flag='A') whose next_run_date is within the last hour.

CREATE TABLE IF NOT EXISTS idp_stats.s_redshift_routines (
    routine_id          INT IDENTITY(1,1) PRIMARY KEY,
    routine_name        VARCHAR(255) NOT NULL,
    schema_name         VARCHAR(128) NOT NULL,
    procedure_name      VARCHAR(255) NOT NULL,
    execution_frequency VARCHAR(10)  NOT NULL,   -- M, D, W, H, 2H, 30m, 15m, 5m
    next_run_date       TIMESTAMP    NOT NULL,
    last_run_date       TIMESTAMP,
    status_flag         CHAR(1)      DEFAULT 'A',  -- A=Active, I=Inactive
    created_date        TIMESTAMP    DEFAULT SYSDATE,
    updated_date        TIMESTAMP    DEFAULT SYSDATE
);

-- Example inserts:
-- INSERT INTO idp_stats.s_redshift_routines (routine_name, schema_name, procedure_name, execution_frequency, next_run_date)
-- VALUES ('Daily Clickstream Aggregation', 'idp_stats', 'sp_clickstream_daily_agg', 'D', '2026-04-23 04:00:00');
--
-- INSERT INTO idp_stats.s_redshift_routines (routine_name, schema_name, procedure_name, execution_frequency, next_run_date)
-- VALUES ('Hourly Spike Detector', 'idp_stats', 'sp_clickstream_spike_detector', 'H', '2026-04-22 10:00:00');
