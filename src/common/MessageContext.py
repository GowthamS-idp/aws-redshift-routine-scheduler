"""MessageContext file"""
from os import environ
from uuid import UUID, uuid4


class MessageContext():
    """MessageContext file"""

    def __init__(self):
        """MessageContext file"""
        self.application_version = environ.get(
            'application_version') or "unknown"
        self.environment_name = environ.get('environment_name') or "unknown"
        self.correlation_id = uuid4()

    @staticmethod
    def from_request(request: dict):
        """MessageContext file"""
        context = MessageContext()

        if "correlationId" in request:
            context.correlation_id = UUID(request["correlationId"])

        return context
