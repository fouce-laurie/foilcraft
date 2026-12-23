from glob import glob
from setuptools import setup

setup(
    name='control',
    version='0.1.0',
    packages=['control'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/control']), ('share/control', ['package.xml'])],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Foilcraft team',
    maintainer_email='foilcraft@example.invalid',
    description='ROS 2 nodes for control',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'motion_controller = control.motion_controller:main'
    ]},
)
