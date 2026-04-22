"""XrayHelper file"""
from typing import Any, Optional

import wrapt
from aws_xray_sdk.core import patch, xray_recorder
from aws_xray_sdk.ext.psycopg2 import patch as psycopg2_patch
from aws_xray_sdk.ext.psycopg2.patch import _xray_register_type_fix

from common.MessageContext import MessageContext


class XRayHelper():
    """XrayHelper file"""
    @staticmethod
    def add_xray_annotations(context: MessageContext):
        """Add XRay annotations"""
        if xray_recorder.current_segment() or xray_recorder.current_subsegment():
            xray_recorder.put_annotation(
                "correlation_id", str(context.correlation_id))
            xray_recorder.put_annotation(
                "application_version", context.application_version)
            xray_recorder.put_annotation(
                "environment", context.environment_name)

    @staticmethod
    def capture(
            name: Optional[str] = None,
            patch_httplib: Optional[bool] = False,
            patch_psycopg2: Optional[bool] = False,
            patch_sqlalchemy_json: Optional[bool] = False):
        """Capture XRay trace"""
        if patch_httplib:
            patch(["httplib"])
        if patch_psycopg2:
            psycopg2_patch()
        if patch_sqlalchemy_json:
            XRayHelper.__patch_for_sqlalchemy_json()
        return xray_recorder.capture(name)

    @staticmethod
    def capture_with_database(name: Optional[str] = None) -> Any:
        """Capture with database"""
        return XRayHelper.capture(name, patch_psycopg2=True, patch_sqlalchemy_json=True)

    @staticmethod
    def __patch_for_sqlalchemy_json():
        """Patch for sqlalchemy json"""
        wrapt.wrap_function_wrapper(
            'psycopg2._json',
            'register_type',
            _xray_register_type_fix
        )
