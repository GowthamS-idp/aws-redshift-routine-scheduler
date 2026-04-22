# pylint: disable=no-member, R1710, I0021
'''
This class get the value from the Secret manager
'''
import base64

import boto3  # type: ignore
from botocore.exceptions import ClientError  # type: ignore


class SecretManagerHelper:
    '''
    This class get the value from the Secret manager
    '''
    @staticmethod
    def get_secret(secret_name, region_name):
        '''
        This Method retrieve the db values.
        Args:
        secret_name :  pass the secret name
        region_name :  aws region name
        Returns     :  db values
        '''
        session = boto3.session.Session()
        client = session.client(
            service_name='secretsmanager',
            region_name=region_name
        )
        try:
            get_secret_value_response = client.get_secret_value(
                SecretId=secret_name
            )
        except ClientError as exception:
            if exception.response['Error']['Code'] in (
                'DecryptionFailureException',
                'InternalServiceErrorException',
                'InvalidParameterException',
                'InvalidRequestException',
                'ResourceNotFoundException'
            ):
                raise exception
        else:
            if 'SecretString' in get_secret_value_response:
                secret = get_secret_value_response['SecretString']
                db_values = secret
            else:
                decoded_binary_secret = base64.b64decode(
                    get_secret_value_response['SecretBinary'])
                db_values = decoded_binary_secret
            return db_values
