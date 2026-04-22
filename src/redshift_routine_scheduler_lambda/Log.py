'''Log class for Redshift Routine Scheduler Lambda'''
from common.BaseLog import BaseLog


class Log(BaseLog):
    """Log class inheriting BaseLog."""

    def __init__(self, request, context):
        self.original_source_app = ""
        super().__init__(request, context)
