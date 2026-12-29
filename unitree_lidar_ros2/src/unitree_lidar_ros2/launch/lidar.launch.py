from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os


def generate_launch_description():
    pkg_share = get_package_share_directory('unitree_lidar_ros2')

    use_rviz = LaunchConfiguration('use_rviz')
    port = LaunchConfiguration('port')

    declare_use_rviz = DeclareLaunchArgument(
        'use_rviz',
        default_value='false',
        description='Launch RViz alongside the lidar node',
    )

    declare_port = DeclareLaunchArgument(
        'port',
        default_value='/dev/ttyUSB0',
        description='Serial port of the lidar, internal to unitree_lidar_ros2 do not use directly in ros2 launch',
    )

    lidar_node = Node(
        package='unitree_lidar_ros2',
        executable='unitree_lidar_ros2_node',
        name='unitree_lidar_ros2_node',
        output='screen',
        parameters=[{
            'port': port,
            'rotate_yaw_bias': 0.0,
            'range_scale': 0.001,
            'range_bias': 0.0,
            'range_max': 50.0,
            'range_min': 0.0,
            'cloud_frame': 'lidar_link',
            'cloud_topic': 'lidar/points',
            'cloud_scan_num': 18,
            'imu_frame': 'lidar_imu_link',
            'imu_topic': 'lidar/imu',
        }],
    )

    # The IMU is fixed inside the lidar with its axes parallel to the lidar frame,
    # its origin in the lidar frame comes from the Unitree L1 docs
    imu_tf_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='lidar_imu_tf',
        arguments=[
            '--x', '-0.007698', '--y', '-0.014655', '--z', '0.00667',
            '--frame-id', 'lidar_link', '--child-frame-id', 'lidar_imu_link',
        ],
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', os.path.join(pkg_share, 'rviz/lidar.rviz')],
        output='log',
        condition=IfCondition(use_rviz),
    )

    return LaunchDescription([
        declare_use_rviz,
        declare_port,
        lidar_node,
        imu_tf_node,
        rviz_node,
    ])
