from glob import glob
from setuptools import setup

setup(
    name='onboard_system',
    version='0.1.0',
    packages=['onboard_system'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/onboard_system']), ('share/onboard_system', ['package.xml'])],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Foilcraft team',
    maintainer_email='foilcraft@example.invalid',
    description='ROS 2 nodes for onboard_system',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'ground_link_gateway = onboard_system.ground_link_gateway:main',
        'safety_supervisor = onboard_system.safety_supervisor:main',
        'diagnostics_logger = onboard_system.diagnostics_logger:main'
    ]},
)
