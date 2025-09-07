import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro

def generate_launch_description():

    pkg_name = 'flim'
    file_subpath = 'description/example_robot.urdf.xacro'

    xacro_file = os.path.join(get_package_share_directory(pkg_name), file_subpath)
    robot_description_raw = xacro.process_file(xacro_file).toxml()

    node_rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output = 'screen',
        parameters=[{'robot_description': robot_description_raw,
                     'use_sim_time': True}]       
    )
    rviz_config_file = os.path.join(get_package_share_directory(pkg_name), 'rviz', 'rvizConfig.rviz')
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': True}]
    )

    default_world_path = os.path.join(get_package_share_directory(pkg_name), 'worlds', 'my_world4.world')
    world_arg = DeclareLaunchArgument('world', default_value=default_world_path, description='Load default world')
    world = LaunchConfiguration('world')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('gazebo_ros'),'launch'), '/gazebo.launch.py']),
            launch_arguments=({'world': world}.items())
            )

    spawn_entity = Node(package='gazebo_ros',
                        executable='spawn_entity.py',
                        arguments=['-topic','robot_description', 
                                   '-entity','my_bot'],
                        output='screen'
                        )

    return LaunchDescription([
        world_arg,
        node_rsp,
        gazebo,
        spawn_entity,
        rviz_node,
        ])