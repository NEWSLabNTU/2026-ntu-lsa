from setuptools import find_packages, setup

package_name = 'golfcart_tools'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='aeon',
    maintainer_email='jerry73204@gmail.com',
    description='Map, localization, rosbag and diagnostics tools for the golf cart',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'aruco_smoke_test = golfcart_tools.diagnostics.aruco_smoke_test:main',
            'diag_inject = golfcart_tools.diagnostics.diag_inject:main',
            'board_range_report = golfcart_tools.localization.board_range_report:main',
            'capture_initial_pose = golfcart_tools.localization.capture_initial_pose:main',
            'check_imu_velocity = golfcart_tools.localization.check_imu_velocity:main',
            'check_ndt_activated = golfcart_tools.localization.check_ndt_activated:main',
            'listen_pose = golfcart_tools.localization.listen_pose:main',
            'ndt_alignment_report = golfcart_tools.localization.ndt_alignment_report:main',
            'ndt_quality_report = golfcart_tools.localization.ndt_quality_report:main',
            'ndt_timeseries = golfcart_tools.localization.ndt_timeseries:main',
            'set_goal_pose = golfcart_tools.localization.set_goal_pose:main',
            'set_initial_pose = golfcart_tools.localization.set_initial_pose:main',
            'centerline_to_lanelet = golfcart_tools.map.centerline_to_lanelet:main',
            'check_lane_clearance = golfcart_tools.map.check_lane_clearance:main',
            'downsample_pcd = golfcart_tools.map.downsample_pcd:main',
            'fit_lane_corridor = golfcart_tools.map.fit_lane_corridor:main',
            'merge_maps = golfcart_tools.map.merge_maps:main',
            'obstacle_grid = golfcart_tools.map.obstacle_grid:main',
            'pcd_floor_plan = golfcart_tools.map.pcd_floor_plan:main',
            'aruco_bag_report = golfcart_tools.rosbag.aruco_bag_report:main',
            'indoor_loop_report = golfcart_tools.rosbag.indoor_loop_report:main',
            'indoor_sim_plot_timeline = golfcart_tools.rosbag.indoor_sim_plot_timeline:main',
            'indoor_sim_profile = golfcart_tools.rosbag.indoor_sim_profile:main',
            'indoor_sim_record_events = golfcart_tools.rosbag.indoor_sim_record_events:main',
            'wait_for_message = golfcart_tools.rosbag.wait_for_message:main',
        ],
    },
)
