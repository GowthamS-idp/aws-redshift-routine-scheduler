# pylint: disable=no-member, W0707
"""
DBInit.py - Create Database connection
"""
import psycopg2
from psycopg2 import OperationalError


class DBInit:
    '''DB Connection'''

    def __init__(self, database=None, user_name=None, password=None, host=None, port=None):
        self.database = database
        self.user_name = user_name
        self.password = password
        self.host = host
        self.port = port

    def _db_connection(self):
        '''Create and return database connection'''
        try:
            connection = psycopg2.connect(dbname=self.database,
                                          host=self.host,
                                          port=self.port,
                                          user=self.user_name,
                                          password=self.password)
            return connection
        except OperationalError as error:
            response_dict = {
                "status_code": 400,
                "error_message": "Connection Fail!" + repr(str(error))
            }
            raise OperationalError(response_dict)
