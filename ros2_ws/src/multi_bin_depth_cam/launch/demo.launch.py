from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution

def generate_launch_description():
    pkg = FindPackageShare('multi_bin_depth_cam')
    world = PathJoinSubstitution([pkg, 'worlds', 'bins_depth_world.world'])
    cfg   = PathJoinSubstitution([pkg, 'config', 'bin_layout.yaml'])

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([FindPackageShare('gazebo_ros'), '/launch', '/gazebo.launch.py']),
        launch_arguments={'world': world}.items()
    )

    node = Node(
        package='multi_bin_depth_cam',
        executable='multi_bin_node',
        name='multi_bin_depth',
        parameters=[{'config_path': cfg}],
        output='screen'
    )

    return LaunchDescription([gazebo, node])
