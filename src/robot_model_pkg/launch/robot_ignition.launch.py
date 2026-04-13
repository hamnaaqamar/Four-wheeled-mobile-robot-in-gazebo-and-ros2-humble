from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import PathJoinSubstitution, Command, FindExecutable
from launch_ros.parameter_descriptions import ParameterValue
import os

def generate_launch_description():
    # Get package path
    pkg_share = FindPackageShare('robot_model_pkg').find('robot_model_pkg')
    urdf_path = os.path.join(pkg_share, 'urdf', 'robot.xacro')
    
    # Process xacro file
    robot_description_raw = Command(['xacro ', urdf_path])
    robot_description = {'robot_description': ParameterValue(robot_description_raw, value_type=str)}
    
    # Robot state publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[robot_description]
    )
    
    # Spawn robot in Gazebo
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'my_robot',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.2'
        ],
        output='screen'
    )
    
    # Start Gazebo
    start_gazebo = ExecuteProcess(
        cmd=['ign', 'gazebo', '-r', 'empty.sdf'],
        output='screen'
    )
    
    # ROS-Gazebo bridge
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/cmd_vel@geometry_msgs/msg/Twist@ignition.msgs.Twist'],
        output='screen'
    )
    
    return LaunchDescription([
        start_gazebo,
        robot_state_publisher,
        spawn_robot,
        bridge
    ])
