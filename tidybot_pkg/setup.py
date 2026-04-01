from setuptools import setup
import os
from glob import glob

package_name = 'tidybot_pkg'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name, f'{package_name}.utils'],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Senior Robotics Engineer',
    maintainer_email='codewitted@gmail.com',
    description='Autonomous object clearing system for AgileX Limo (TidyBot Coursework Benchmark)',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'brain = tidybot_pkg.brain_node:main',
            'perception = tidybot_pkg.perception_node:main',
            'controller = tidybot_pkg.controller_node:main',
            'logger = tidybot_pkg.logger_node:main',
        ],
    },
)
