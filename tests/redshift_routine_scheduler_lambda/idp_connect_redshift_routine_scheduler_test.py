import os
import unittest
from unittest import TestCase
from unittest.mock import MagicMock

from aws_lambda_context import LambdaContext
from aws_xray_sdk import global_sdk_config
import uuid


context = LambdaContext()
context.function_name = "unit test"
context.invoked_function_arn = "unit test"
unique_id = str(uuid.uuid4())

from common.SecretManagerHelper import SecretManagerHelper as ssm

os.environ['REGION'] = unique_id
os.environ['ENV'] = unique_id
SECRET_MANAGER = unique_id
secret_values = {'databaseName': unique_id,
                 'hostName': unique_id,
                 'password': unique_id,
                 'userName': unique_id,
                 'portNumber': unique_id}
ssm.get_secret = MagicMock(return_value=secret_values)
global_sdk_config.set_sdk_enabled(False)
from redshift_routine_scheduler_lambda import idp_connect_redshift_routine_scheduler as rs

rs.get_routines_from_db = MagicMock(return_value=[
    (1, 'Daily Agg', 'idp_stats', 'sp_daily_agg', 'D'),
    (2, 'Hourly Spike', 'idp_stats', 'sp_spike_detector', 'H'),
    (3, 'Weekly Report', 'idp_stats', 'sp_weekly_report', 'W'),
    (4, 'Monthly Cleanup', 'idp_stats', 'sp_monthly_cleanup', 'M'),
    (5, 'Every 30m', 'idp_stats', 'sp_30m_job', '30m'),
    (6, 'Every 15m', 'idp_stats', 'sp_15m_job', '15m'),
    (7, 'Every 5m', 'idp_stats', 'sp_5m_job', '5m'),
    (8, 'Every 2H', 'idp_stats', 'sp_2h_job', '2H'),
])
rs.call_procedure = MagicMock(return_value=True)


class RedshiftRoutineSchedulerLambda(TestCase):

    def test_main_triggers_all_routines_successfully(self):
        event = {
            'version': '0',
            'id': 'test-event-id',
            'detail-type': 'Scheduled Event',
            'source': 'aws.events',
            'account': '800023478002',
            'time': '2026-04-22T10:00:00Z',
            'region': 'ap-southeast-1',
            'resources': ['arn:aws:events:ap-southeast-1:800023478002:rule/dev_redshift_routine_scheduler_lambda_invoker'],
            'detail': {}
        }
        rs.main(event, context)
        self.assertEqual(rs.call_procedure.call_count, 8)

    def test_main_handles_failed_procedure(self):
        rs.call_procedure.reset_mock()
        rs.call_procedure.return_value = False
        event = {
            'version': '0',
            'id': 'test-event-id',
            'detail-type': 'Scheduled Event',
            'source': 'aws.events',
            'account': '800023478002',
            'time': '2026-04-22T10:00:00Z',
            'region': 'ap-southeast-1',
            'resources': [],
            'detail': {}
        }
        rs.main(event, context)
        self.assertEqual(rs.call_procedure.call_count, 8)
        # Reset for other tests
        rs.call_procedure.return_value = True


if __name__ == '__main__':
    unittest.main()
