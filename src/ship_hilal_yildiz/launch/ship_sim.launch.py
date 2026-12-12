import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('ship_hilal_yildiz')
    world_path = os.path.join(pkg_share, 'worlds', 'sea_world.world')
    urdf_path = os.path.join(pkg_share, 'urdf', 'ship_usv.urdf')

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py',
            )
        ),
        launch_arguments={'world': world_path}.items(),
    )

    spawn_ship = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', 'ship_usv',
            '-file', urdf_path,
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.05',
        ],
        output='screen',
    )

    hilal_node = Node(
        package='ship_hilal_yildiz',
        executable='hilal_node',
        output='screen',
    )

    yildiz_node = Node(
        package='ship_hilal_yildiz',
        executable='yildiz_node',
        output='screen',
    )

    return LaunchDescription([
        gazebo,
        spawn_ship,
        hilal_node,
        yildiz_node,
    ])
