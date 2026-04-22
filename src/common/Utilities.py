'''This python programe check the validation and common usage method'''
import json
import os
import sys
import traceback

from common.constant import SECRET_NAME
from common.SecretManagerHelper import SecretManagerHelper as ssm_value
from service.DBInit import DBInit as DB


class Util:
    '''This class contains different method validation and common usage method'''
    @staticmethod
    def is_blank_or_none(data: str) -> bool:
        """Check if the given data is empty or None."""
        if data is None or (isinstance(data, str) and (data.strip() == '' or data.strip().lower() == 'null')):
            return True
        return False

    @staticmethod
    def is_empty_array(arr: list) -> bool:
        """Check given array is empty or not."""
        if arr is None or arr == [] or len(arr) == 0 or arr == [""]:
            return True
        return False

    @staticmethod
    def handle_exception() -> str:
        """Method is used to convert error to str."""
        exception_type, exception_object, exception_traceback = sys.exc_info()
        filename, line_number, funname, line = traceback.extract_tb(
            exception_traceback)[-1]
        exception_str_list = [str(exception_type), ':', str(
            exception_object), "in", str(filename), str(line_number), str(funname), str(line)]
        return " ".join(exception_str_list)

    @staticmethod
    def create_db_object():
        """Method is used to create DB obj which helps in creating connection."""
        database_name = ""
        db_host_name = ""
        db_password = ""
        db_username = ""
        db_port_number = ""
        region = os.getenv('REGION', '')
        ssm_db_values = ssm_value.get_secret(SECRET_NAME, region)
        if isinstance(ssm_db_values, str):
            secret_value = json.loads(ssm_db_values)
            database_name = secret_value['databaseName']
            db_host_name = secret_value['hostName']
            db_password = secret_value['password']
            db_username = secret_value['userName']
            db_port_number = secret_value['portNumber']

        db_connect = DB(
            user_name=db_username,
            password=db_password,
            database=database_name,
            port=db_port_number,
            host=db_host_name
        )
        return db_connect
