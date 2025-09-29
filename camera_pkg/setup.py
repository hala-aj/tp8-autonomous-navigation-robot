from setuptools import find_packages, setup

package_name = 'camera_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(include=['camera_pkg', 'camera_pkg.*'], exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/resource', ['resource/model_float16.tflite']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='hala',
    maintainer_email='hala@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'image_processing_node = camera_pkg.image_processing:main',
        ],
    },
)
