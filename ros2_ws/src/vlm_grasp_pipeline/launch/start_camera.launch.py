import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess

def generate_launch_description():
    
    # define paths
    pkg_path = get_package_share_directory('vlm_grasp_pipeline')
    world_file = os.path.join(pkg_path, 'worlds', 'sim_world.world')
    
    # create gazebo process
    start_gazebo = ExecuteProcess(
        cmd=['gazebo', '--verbose', '-s', 'libgazebo_ros_factory.so', world_file],
        output='screen'
    )
    
    return LaunchDescription([
        start_gazebo
    ])