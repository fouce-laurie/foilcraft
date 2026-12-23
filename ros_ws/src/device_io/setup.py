from glob import glob
from setuptools import setup

setup(
    name='device_io',
    version='0.1.0',
    packages=['device_io'],
    data_files=[('share/ament_index/resource_index/packages', ['resource/device_io']), ('share/device_io', ['package.xml', 'README.md']), ('share/device_io/config', glob('config/*')), ('share/device_io/tools', glob('tools/*.py')), ('share/device_io/docs', glob('docs/*.md') + glob('docs/*.json')), ('share/device_io/firmware', glob('firmware/*.c') + glob('firmware/*.h'))],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Foilcraft team',
    maintainer_email='foilcraft@example.invalid',
    description='ROS 2 nodes for device_io',
    license='Apache-2.0',
    entry_points={'console_scripts': [
        'io_gateway = device_io.io_gateway:main',
        'ins_gateway = device_io.ins_gateway:main',
        'camera_gateway = device_io.camera_gateway:main'
    ]},
)
