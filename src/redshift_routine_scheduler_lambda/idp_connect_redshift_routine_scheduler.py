# pylint: disable=no-member, W0212, I0021
"""
# @Python programe
# @Name: idp_connect_redshift_routine_scheduler.py
# @Author: Gowtham S
# @Since: April 2026
# @version: 1.0
# @See: This python programe schedules and triggers Redshift stored procedures.
#       It reads from s_redshift_routines table, triggers each procedure via CALL,
#       updates next_run_date, and exits without waiting for completion.
"""

import json
import os
from datetime import datetime, timezone

import psycopg2

from common.LambdaException import LambdaException
from common.MessageContext import MessageContext
from common.Utilities import Util
from redshift_routine_scheduler_lambda.Log import Log
from service.XRayHelper import XRayHelper

region = os.getenv('REGION', 'REGION')


def get_routines_from_db(log, invoked_function_arn, function_name):  # pragma: no cover
    """
    Fetch active routines from s_redshift_routines table whose next_run_date
    falls within the last hour, trigger each procedure, and update next_run_date.
    Returns:
        data: rows from s_redshift_routines table.
    """
    try:
        cursor = None
        connection = None
        db_obj = Util.create_db_object()
        connection = db_obj._db_connection()
        cursor = connection.cursor()

        fetch_routines = '''SELECT routine_id, routine_name, schema_name, procedure_name, execution_frequency
                                    FROM idp_stats.s_redshift_routines
                                    WHERE next_run_date between dateadd(hour, -1, sysdate) and sysdate and status_flag = 'A' '''
        cursor.execute(fetch_routines)
        data = cursor.fetchall()
        for record in data:
            execution_frequency = record[4]
            routine_id = record[0]
            update_routine = None
            if execution_frequency == 'M':
                update_routine = '''UPDATE idp_stats.s_redshift_routines
                                    SET next_run_date = add_months(next_run_date, 1),
                                        last_run_date = sysdate
                                    WHERE routine_id = %s'''
            elif execution_frequency == 'D':
                update_routine = '''UPDATE idp_stats.s_redshift_routines
                                    SET next_run_date = dateadd(day, 1, next_run_date),
                                        last_run_date = sysdate
                                    WHERE routine_id = %s'''
            elif execution_frequency == 'W':
                update_routine = '''UPDATE idp_stats.s_redshift_routines
                                    SET next_run_date = dateadd(day, 7, next_run_date),
                                        last_run_date = sysdate
                                    WHERE routine_id = %s'''
            elif execution_frequency == 'H':
                update_routine = '''UPDATE idp_stats.s_redshift_routines
                                    SET next_run_date = dateadd(hour, 1, next_run_date),
                                        last_run_date = sysdate
                                    WHERE routine_id = %s'''
            elif execution_frequency == '2H':
                update_routine = '''UPDATE idp_stats.s_redshift_routines
                                    SET next_run_date = dateadd(hour, 2, next_run_date),
                                        last_run_date = sysdate
                                    WHERE routine_id = %s'''
            elif execution_frequency == '30m':
                update_routine = '''UPDATE idp_stats.s_redshift_routines
                                    SET next_run_date = dateadd(minute, 30, next_run_date),
                                        last_run_date = sysdate
                                    WHERE routine_id = %s'''
            elif execution_frequency == '15m':
                update_routine = '''UPDATE idp_stats.s_redshift_routines
                                    SET next_run_date = dateadd(minute, 15, next_run_date),
                                        last_run_date = sysdate
                                    WHERE routine_id = %s'''
            elif execution_frequency == '5m':
                update_routine = '''UPDATE idp_stats.s_redshift_routines
                                    SET next_run_date = dateadd(minute, 5, next_run_date),
                                        last_run_date = sysdate
                                    WHERE routine_id = %s'''
            else:
                log.push({
                    "message_type": "ERROR",
                    "message": f"Unrecognized execution frequency: {execution_frequency} for routine ID: {routine_id}"
                })

            if update_routine:
                cursor.execute(update_routine, (routine_id,))
        connection.commit()
        return data
    except psycopg2.OperationalError as error:
        exception_message = Util.handle_exception()
        log.push({
            "message_type": "ERROR",
            "error": exception_message,
            "response_timestamp": str(datetime.now(timezone.utc)),
            "invoked_arn": invoked_function_arn,
            "invoked_component": function_name
        })
        exception_type = error.__class__.__name__
        api_exception_obj = {
            "status": 500,
            "type": exception_type,
            "message": exception_message
        }
        api_exception_json = json.dumps(api_exception_obj)
        raise LambdaException(api_exception_json) from error


def call_procedure(schema_name, procedure_name, log):  # pragma: no cover
    """
    Trigger a Redshift stored procedure via CALL statement.
    Opens a separate connection, issues the CALL, and returns immediately
    without waiting for the procedure to complete.
    Args:
        schema_name: schema where the procedure lives
        procedure_name: name of the stored procedure
        log: logger instance
    Returns: True if CALL was issued successfully, False otherwise
    """
    connection = None
    try:
        db_obj = Util.create_db_object()
        connection = db_obj._db_connection()
        connection.autocommit = True
        cursor = connection.cursor()
        call_stmt = f"CALL {schema_name}.{procedure_name}()"
        log.push({
            "message": f"Triggering procedure: {call_stmt}",
            "invocation_timestamp": str(datetime.now(timezone.utc)),
            "response_timestamp": str(datetime.now(timezone.utc))
        })
        cursor.execute(call_stmt)
        return True
    except Exception as error:
        exception_message = Util.handle_exception()
        log.push({
            "message_type": "ERROR",
            "message": f"Failed to call {schema_name}.{procedure_name}: {exception_message}",
            "response_timestamp": str(datetime.now(timezone.utc))
        })
        return False
    finally:
        if connection:
            try:
                connection.close()
            except Exception:
                pass


@XRayHelper.capture_with_database("execute")
def main(event, context):
    """
    Main Lambda handler. Reads scheduled routines from Redshift,
    triggers each stored procedure via CALL, and exits.
    """
    log = Log(event, context)
    invoked_function_arn = context.invoked_function_arn
    function_name = context.function_name
    XRayHelper.add_xray_annotations(MessageContext.from_request(event))
    try:
        routines = get_routines_from_db(log, invoked_function_arn, function_name)
        for routine in routines:
            routine_id = routine[0]
            routine_name = routine[1]
            schema_name = routine[2]
            procedure_name = routine[3]
            success = call_procedure(schema_name, procedure_name, log)
            if success:
                log.push({
                    "message": f"Routine '{routine_name}' (ID: {routine_id}) - procedure {schema_name}.{procedure_name} triggered successfully",
                    "invocation_timestamp": str(datetime.now(timezone.utc)),
                    "response_timestamp": str(datetime.now(timezone.utc))
                })
            else:
                log.push({
                    "message_type": "ERROR",
                    "message": f"Routine '{routine_name}' (ID: {routine_id}) - failed to trigger {schema_name}.{procedure_name}",
                    "response_timestamp": str(datetime.now(timezone.utc))
                })
    except Exception as error:
        exception_message = Util.handle_exception()
        log.push({
            "message_type": "ERROR",
            "error": exception_message,
            "response_timestamp": str(datetime.now(timezone.utc)),
            "invoked_arn": invoked_function_arn,
            "invoked_component": function_name
        })
        exception_type = error.__class__.__name__
        api_exception_obj = {
            "status": 500,
            "type": exception_type,
            "message": exception_message
        }
        api_exception_json = json.dumps(api_exception_obj)
        raise LambdaException(api_exception_json) from error
