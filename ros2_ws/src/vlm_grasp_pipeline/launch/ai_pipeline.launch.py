import os
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_path = get_package_share_directory('vlm_grasp_pipeline')
    urdf_file = os.path.join(pkg_path, 'urdf', 'simple_arm.urdf')
    
    # launch gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_path, 'launch', 'start_camera.launch.py')
        )
    )
    
    # spawn robot in gazebo
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-entity', 'simple_arm', '-file', urdf_file, '-x', '0.0', '-y', '0.0', '-z', '0.0'],
        output='screen'
    )
    
    # run color perception
    hsv_node = Node(
        package='vlm_grasp_pipeline',
        executable='hsv_wrapper',
        name='hsv_wrapper'
    )
    
    # run ai inference
    grasp_node = Node(
        package='vlm_grasp_pipeline',
        executable='ai_grasp',
        name='ai_grasp'
    )
    
    # run rviz
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2'
    )
    
    return LaunchDescription([
        gazebo_launch,
        spawn_robot,
        hsv_node,
        grasp_node,
        rviz_node
    ])