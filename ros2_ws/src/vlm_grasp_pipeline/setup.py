import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'vlm_grasp_pipeline'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        # register package in ros 2 index
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        
        # include launch files
        (os.path.join('share', package_name, 'launch'), 
         glob(os.path.join('launch', '*launch.[pxy][yma]*'))),
         
        # include world files
        (os.path.join('share', package_name, 'worlds'), 
         glob(os.path.join('worlds', '*.world'))),

        # include urdf files
        (os.path.join('share', package_name, 'urdf'), 
         glob(os.path.join('urdf', '*.urdf'))),
         
        # include ai model weights
        (os.path.join('share', package_name, 'weights'), 
         glob(os.path.join('weights', '*.tar'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='rosuser',
    maintainer_email='niels.minguez07@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': ['pytest'],
    },
    entry_points={
        'console_scripts': [
                'vlm_wrapper = vlm_grasp_pipeline.vlm_wrapper:main',
                'hsv_wrapper = vlm_grasp_pipeline.hsv_wrapper:main',
                'classic_grasp = vlm_grasp_pipeline.classic_grasp_node:main',
                'ai_grasp = vlm_grasp_pipeline.ai_grasp_node:main',
        ],
    },
)