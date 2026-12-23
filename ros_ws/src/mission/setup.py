from glob import glob
from setuptools import setup

setup(
    name='mission',
    version='0.1.0',
    packages=['mission'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/mission']), ('share/mission', ['package.xml'])],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Foilcraft team',
    maintainer_email='foilcraft@example.invalid',
    description='ROS 2 nodes for mission',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'mode_manager = mission.mode_manager:main',
        'mission_manager = mission.mission_manager:main'
    ]},
)
