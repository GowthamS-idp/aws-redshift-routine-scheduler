"""Import BaseLog module."""
import json
import logging
from copy import copy
from datetime import datetime, timezone
from uuid import uuid4

logger = logging.getLogger()
logger.setLevel(logging.INFO)


class BaseLog:
    """Base logging class."""

    correlation_id = ''
    message_type = ''
    message = ''
    error = ''
    invoked_component = ''
    invoker_agent = ''
    target_idp_application = ''
    request_payload = ''
    original_source_app = ''
    invocation_timestamp = None
    response_timestamp = None

    def __init__(self, request, context):
        self.request = request
        self.context = context

    def add_request_context(self, request, context):
        self.request = request
        self.context = context

    def to_json(self):
        new_obj = copy(self)
        del new_obj.request
        del new_obj.context
        return json.dumps(new_obj, default=lambda o: o.__dict__, sort_keys=True, indent=4)

    def __log_info(self):
        self.error = None
        self.message_type = "INFO"
        logger.info(self.to_json())

    def __log_warning(self):
        self.error = None
        self.message_type = "WARNING"
        logger.warning(self.to_json())

    def __log_fatal(self):
        self.error = None
        self.message_type = "FATAL"
        logger.fatal(self.to_json())

    def __log_error(self):
        logger.error(self.to_json())

    def push(self, log_details: dict):
        self.correlation_id = self.getcorrelation_id()
        self.invoker_agent = self.get_user_agent()
        self.response_timestamp = str(datetime.now(timezone.utc))
        self.invoked_component = self.get_invoked_component()
        self.invocation_timestamp = self.get_invocation_timestamp()

        for key, value in log_details.items():
            setattr(self, key, value)

        if self.message_type == "ERROR":
            self.__log_error()
        elif self.message_type == "WARNING":
            self.__log_warning()
        elif self.message_type == "FATAL":
            self.__log_fatal()
        else:
            self.__log_info()

    def get_correlation_id_from_request(self):
        for record in self.request['Records']:
            body_inpayload = {}
            if "body" in record:
                body_inpayload = json.loads(record['body'])
            elif "Sns" in record:
                body_inpayload = record['Sns']
            if 'Message' in body_inpayload:
                message_inpayload = json.loads(body_inpayload['Message'])
                if "meta-data" in message_inpayload:
                    meta_data = message_inpayload["meta-data"]
                    if "event-id" in meta_data:
                        return meta_data['event-id']
        return None

    def getcorrelation_id(self):
        if self.correlation_id != '':
            return self.correlation_id
        if "correlation_id" in self.request:
            self.correlation_id = self.request["correlation_id"]
            return self.correlation_id
        if "Records" in self.request:
            return self.get_correlation_id_from_request()
        if 'params' in self.request and 'header' in self.request['params']\
                and self.request['params']['header'].get('X-Correlation-ID'):
            return self.request['params']['header']['X-Correlation-ID']
        if "requestContext" in self.request and "requestId" in self.request['requestContext']:
            self.correlation_id = self.request['requestContext']["requestId"]
            return self.correlation_id
        self.correlation_id = uuid4()
        return str(self.correlation_id)

    def get_user_agent(self):
        if self.invoker_agent != '':
            return self.invoker_agent
        if 'params' in self.request and 'header' in self.request['params']\
                and 'User-Agent' in self.request['params']['header']:
            return self.request['params']['header']['User-Agent']
        return None

    def get_invoked_component(self):
        return self.context.function_name

    def get_invocation_timestamp(self):
        if "requestContext" in self.request\
                and "requestTimeEpoch" in self.request['requestContext']:
            return self.request['requestContext']['requestTimeEpoch']
        return None
