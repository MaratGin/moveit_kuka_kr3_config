from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    robot_namespace = LaunchConfiguration("robot_namespace")
    tf_prefix = LaunchConfiguration("tf_prefix")
    use_sim_time = LaunchConfiguration("use_sim_time")

    # robot_description_xacro = PathJoinSubstitution([
    #     FindPackageShare("kuka_kr3_model"),
    #     "urdf",
    #     "kuka_kr3_gripper.urdf.xacro",
    # ])

    moveit_config = (
        MoveItConfigsBuilder(
            robot_name="kuka_kr3",
            package_name="moveit_kuka_kr3_config",
        )
        .robot_description(
            file_path="config/kuka.urdf.xacro",
            mappings={
                "tf_prefix": "kuka_",
                "prefix": "kuka_",
                "namespace": "kuka",
            },
        )
        .robot_description_semantic(
            file_path="config/kuka.srdf",
        )
        .robot_description_kinematics(
            file_path="config/kinematics.yaml"
        )
        .trajectory_execution(
            file_path="config/moveit_controllers.yaml",
        )
        .planning_pipelines(
            pipelines=["ompl"],
            default_planning_pipeline="ompl",
        )
        .to_moveit_configs()
    )

    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        # namespace="kuka",
        output="screen",
        parameters=[
            moveit_config.to_dict(),
            {"use_sim_time": True},
        ],
        remappings=[
            ("/joint_states", "/kuka/joint_states"),
        ],
    )

    rviz_config_file = PathJoinSubstitution([
        FindPackageShare("moveit_kuka_kr3_config"),
        "config",
        "moveit.rviz",
    ])

    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        output="screen",
        arguments=[
            "-d",
            str(moveit_config.package_path / "config" / "moveit.rviz"),
        ],
        parameters=[
            moveit_config.robot_description,
            moveit_config.robot_description_semantic,
            moveit_config.robot_description_kinematics,
            moveit_config.planning_pipelines,
            moveit_config.joint_limits,
            {"use_sim_time": True},

        ],
        remappings=[
            ("/joint_states", "/kuka/joint_states"),
        ],
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            "robot_namespace",
            default_value="kuka",
        ),

        DeclareLaunchArgument(
            "tf_prefix",
            default_value="kuka_",
        ),

        # DeclareLaunchArgument(
        #     "use_sim_time",
        #     default_value="true",
        # ),

        move_group_node,
        rviz_node,
    ])