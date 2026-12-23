from glob import glob
from setuptools import setup

setup(
    name='navigation',
    version='0.1.0',
    packages=['navigation'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/navigation']), ('share/navigation', ['package.xml'])],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Foilcraft team',
    maintainer_email='foilcraft@example.invalid',
    description='ROS 2 nodes for navigation',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'navigation_fusion = navigation.navigation_fusion:main',
        'path_planner = navigation.path_planner:main',
        'vehicle_state = navigation.vehicle_state:main'
    ]},
)
