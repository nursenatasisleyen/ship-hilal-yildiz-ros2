from glob import glob
import os
from setuptools import setup

package_name = 'ship_hilal_yildiz'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf')),
        (os.path.join('share', package_name, 'worlds'), glob('worlds/*.world')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='nursena',
    maintainer_email='nursena@todo.todo',
    description='Gemi modeli ile Gazebo uzerinde Hilal ve Yildiz rotasi cizimi',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'hilal_node = ship_hilal_yildiz.hilal_node:main',
            'yildiz_node = ship_hilal_yildiz.yildiz_node:main',
        ],
    },
)
