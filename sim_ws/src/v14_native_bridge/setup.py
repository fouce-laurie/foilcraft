from glob import glob
from setuptools import setup
setup(name='v14_native_bridge',version='0.1.0',packages=['v14_native_bridge'],data_files=[('share/ament_index/resource_index/packages',['resource/v14_native_bridge']),('share/v14_native_bridge',['package.xml']),('share/v14_native_bridge/launch',glob('launch/*.py')),('share/v14_native_bridge/config',glob('config/*.yaml'))],install_requires=['setuptools'],maintainer='Foilcraft',maintainer_email='foilcraft@example.invalid',description='Original V14 device adapter',license='Apache-2.0')
