import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    """
    Launches the full TidyBot system.
    Includes brain, perception, controller, and logger nodes.
    """
    package_name = 'tidybot_pkg'
    
    # Configuration parameters
    params_file = os.path.join(
        get_package_share_directory(package_name),
        'config',
        'params.yaml'
    )
    
    # Nodes
    brain_node = Node(
        package=package_name,
        executable='brain',
        name='brain_node',
        output='screen',
        parameters=[params_file]
    )
    
    perception_node = Node(
        package=package_name,
        executable='perception',
        name='perception_node',
        output='screen',
        parameters=[params_file]
    )
    
    controller_node = Node(
        package=package_name,
        executable='controller',
        name='controller_node',
        output='screen',
        parameters=[params_file],
        remappings=[('/cmd_vel_raw', '/cmd_vel_raw')] # Brain publishes here
    )
    
    logger_node = Node(
        package=package_name,
        executable='logger',
        name='logger_node',
        output='screen',
        parameters=[params_file]
    )
    
    return LaunchDescription([
        brain_node,
        perception_node,
        controller_node,
        logger_node
    ])
