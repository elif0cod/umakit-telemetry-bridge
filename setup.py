import os
from glob import glob
from setuptools import setup, find_packages

package_name = 'umakit_telemetry'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, package_name), glob('umakit_telemetry/config.json')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='elif',
    maintainer_email='elif@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'telemetry_publisher = umakit_telemetry.telemetry_publisher:main',
            'telemetry_subscriber = umakit_telemetry.telemetry_subscriber:main',
            'telemetry_bridge = umakit_telemetry.telemetry_bridge:main',
        ],
    },
)
