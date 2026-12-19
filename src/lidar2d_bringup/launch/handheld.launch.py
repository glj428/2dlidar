from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def resource(package, folder, filename):
    return PathJoinSubstitution([FindPackageShare(package), folder, filename])


def fixed_transform(parent, child):
    # 手持时三个原点重合，静态发布器默认使用零平移和单位旋转。
    return Node(package='tf2_ros', executable='static_transform_publisher',
                name=f'{parent}_to_{child}',
                arguments=['--frame-id', parent, '--child-frame-id', child])


def generate_launch_description():
    base = 'base_footprint'
    return LaunchDescription([
        DeclareLaunchArgument('driver', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        fixed_transform(base, 'base_link'),
        fixed_transform('base_link', 'laser'),
        Node(package='ydlidar_ros2_driver', executable='ydlidar_ros2_driver_node',
             name='ydlidar_ros2_driver_node', output='screen',
             condition=IfCondition(LaunchConfiguration('driver')),
             parameters=[resource('ydlidar_ros2_driver', 'params', 'ydlidar_x3.yaml')]),
        # RF2O 从连续扫描估计 odom -> base_footprint。
        Node(package='rf2o_laser_odometry', executable='rf2o_laser_odometry_node',
             name='rf2o_laser_odometry', output='screen',
             parameters=[{'laser_scan_topic': '/scan', 'odom_topic': '/odom_rf2o',
                          'base_frame_id': base, 'odom_frame_id': 'odom',
                          'publish_tf': True, 'init_pose_from_topic': '', 'freq': 20.0}]),
        # SLAM 负责 map -> odom 和栅格地图，实机使用系统时间。
        Node(package='slam_toolbox', executable='async_slam_toolbox_node',
             name='slam_toolbox', output='screen',
             parameters=[resource('slam_toolbox', 'config', 'mapper_params_online_async.yaml'),
                         {'use_sim_time': False, 'base_frame': base, 'odom_frame': 'odom',
                          'map_frame': 'map', 'scan_topic': '/scan'}]),
        Node(package='rviz2', executable='rviz2',
             condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', resource('lidar2d_bringup', 'rviz', 'mapping.rviz')]),
    ])
