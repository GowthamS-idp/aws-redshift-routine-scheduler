"""constants data used in lambda function."""
import os

ENV = os.getenv('ENV', '')
SECRET_NAME = f"{ENV}_redshift_routine_scheduler_secret_manager"
