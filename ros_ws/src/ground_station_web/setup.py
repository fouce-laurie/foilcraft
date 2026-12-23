from glob import glob
from setuptools import setup

setup(
    name='ground_station_web',
    version='0.1.0',
    packages=['ground_station_web'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/ground_station_web']),
        ('share/ground_station_web', ['package.xml']),
        ('share/ground_station_web/web', glob('web/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Foilcraft team',
    maintainer_email='foilcraft@example.invalid',
    description='Web ground station for waypoint missions and original V14 simulation',
    license='Apache-2.0',
    entry_points={'console_scripts': ['ground_station_web = ground_station_web.server:main']},
)
