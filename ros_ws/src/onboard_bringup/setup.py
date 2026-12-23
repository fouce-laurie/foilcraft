from glob import glob
from setuptools import setup

setup(
    name='onboard_bringup',
    version='0.1.0',
    packages=['onboard_bringup'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/onboard_bringup']), ('share/onboard_bringup', ['package.xml']), ('share/onboard_bringup/launch', glob('launch/*.launch.py')), ('share/onboard_bringup/config', glob('config/*.yaml'))],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Foilcraft team',
    maintainer_email='foilcraft@example.invalid',
    description='ROS 2 nodes for onboard_bringup',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        
    ]},
)
