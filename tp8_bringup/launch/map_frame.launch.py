import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python import get_package_share_path

def generate_launch_description():
    # paths to configuration and map files
    map_file = os.path.join(get_package_share_path("navigation_pkg"), "maps", "empty_map.yaml")
    ekf_yaml = os.path.join(get_package_share_path("navigation_pkg"), "config", "ekf_and_gps.yaml")
    nav2_yaml = os.path.join(get_package_share_path("navigation_pkg"), "config", "nav2_params.yaml")

    map_server = Node(
            package='nav2_map_server',
            executable='map_server',
            name='map_server',
            output='screen',
            parameters=[
                        {'use_sim_time': True},
                        {'yaml_filename': map_file}]
        )

    ekf_map_node = Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_map',
            output='screen',
            parameters=[ekf_yaml],
            remappings=[
                ('odometry/filtered', 'odometry/global')
            ]
        )

    ekf_odom_node = Node(
            package='robot_localization',
            executable='ekf_node',
            name='ekf_filter_odom',
            output='screen',
            parameters=[ekf_yaml],
            remappings=[
                ("odometry/filtered", "odometry/local")
            ]
        )

    navsat_transform_node = Node(
            package='robot_localization',
            executable='navsat_transform_node',
            name='navsat_transform',
            output='screen',
            parameters=[ekf_yaml]
        )

    controller_server = Node(
            package='nav2_controller',
            executable='controller_server',
            name='controller_server',
            output='screen',
            parameters=[nav2_yaml],
            prefix=['gdb -ex run --args']
        )

    planner_server = Node(
            package='nav2_planner',
            executable='planner_server',
            name='planner_server',
            output='screen',
            parameters=[nav2_yaml]
        )

    behavior_server = Node(
            package='nav2_behaviors',
            executable='behavior_server',
            name='behavior_server',
            output='screen',
            parameters=[nav2_yaml],
            prefix=['gdb -ex run --args']
        )

    bt_navigator = Node(
            package='nav2_bt_navigator',
            executable='bt_navigator',
            name='bt_navigator',
            output='screen',
            parameters=[nav2_yaml]
        )

    waypoint_follower = Node(
            package='nav2_waypoint_follower',
            executable='waypoint_follower',
            name='waypoint_follower',
            output='screen',
            parameters=[nav2_yaml]
        )

    velocity_smoother = Node(
            package='nav2_velocity_smoother',
            executable='velocity_smoother',
            name='velocity_smoother',
            output='screen',
            parameters=[nav2_yaml]
        )

    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'autostart': True,
            'node_names': ['map_server', 'controller_server', 'planner_server',
                           'behavior_server', 'bt_navigator', 'waypoint_follower',
                           'velocity_smoother']
        }]
    )

    collision_monitor_node = Node(
        package="nav2_collision_monitor",
        executable="collision_monitor",
        name="collision_monitor",
        output="screen",
        parameters=[nav2_yaml]
    )

    smoother_server_node = Node(
    package='nav2_smoother',
    executable='smoother_server',
    name='smoother_server',
    output='screen',
    parameters=[nav2_yaml]
    )   

    return LaunchDescription([
        ekf_odom_node,
        ekf_map_node,
        navsat_transform_node,
        map_server,
        controller_server,
        planner_server,
        behavior_server,
        bt_navigator,
        waypoint_follower,
        velocity_smoother,
        lifecycle_manager,
        collision_monitor_node,
        smoother_server_node
    ])