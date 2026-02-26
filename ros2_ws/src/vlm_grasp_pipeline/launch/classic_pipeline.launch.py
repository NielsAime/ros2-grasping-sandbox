# launch classic pipeline
import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    
    # get package path
    pkg_path = get_package_share_directory('vlm_grasp_pipeline')
    
    # include gazebo launch
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_path, 'launch', 'start_camera.launch.py')
        )
    )
    
    # hsv perception node
    hsv_node = Node(
        package='vlm_grasp_pipeline',
        executable='hsv_wrapper',
        name='hsv_wrapper'
    )
    
    # classic grasp node
    grasp_node = Node(
        package='vlm_grasp_pipeline',
        executable='classic_grasp',
        name='classic_grasp'
    )
    
    # rviz interface
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2'
    )
    
    return LaunchDescription([
        gazebo_launch,
        hsv_node,
        grasp_node,
        rviz_node,
        
    ])