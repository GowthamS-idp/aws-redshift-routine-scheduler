# aws-redshift-routine-scheduler

Lambda-based scheduler that reads stored procedure configurations from a Redshift table (`idp_stats.s_redshift_routines`) and triggers them via `CALL` on schedule — fire-and-forget, no waiting for completion.

## How It Works

1. CloudWatch Event triggers the Lambda on a cron schedule
2. Lambda queries `idp_stats.s_redshift_routines` for active routines (`status_flag='A'`) whose `next_run_date` is within the last hour
3. For each routine, it issues `CALL schema_name.procedure_name()` on a separate autocommit connection
4. Updates `next_run_date` based on `execution_frequency` (M/D/W/H/2H/30m/15m/5m)
5. Exits without waiting for procedure completion

## Table Setup

Run `sql/create_s_redshift_routines.sql` in Redshift to create the scheduling table.

## Local Testing

```bash
pip install -e .
pip install -r requirements.txt
python -m pytest tests/ -v
```

## Deployment

Terraform in `terraform/` directory — same pattern as `aws-dms-task-scheduler-dss`.
