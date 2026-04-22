'''
SetUp src package Globally
'''

from setuptools import find_packages, setup

setup(name='Data Services Redshift Routine Scheduler',
      version='1.0',
      packages=find_packages(where="src"),
      package_dir={'': 'src'},
      zip_safe=False)
