#!/usr/bin/env python3

import rclpy
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from geometry_msgs.msg import PoseStamped
import tf_transformations
import math
import time

def create_pose_stamped(navigator, pos_x, pos_y, rot_z):
    """Create a PoseStamped message with given position and rotation"""
    q_x, q_y, q_z, q_w = tf_transformations.quaternion_from_euler(0.0, 0.0, rot_z)
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = pos_x
    pose.pose.position.y = pos_y
    pose.pose.position.z = 0.0
    pose.pose.orientation.x = q_x
    pose.pose.orientation.y = q_y
    pose.pose.orientation.z = q_z
    pose.pose.orientation.w = q_w
    return pose

def main():
    rclpy.init()
    
    
    navigator = BasicNavigator()
    
    # navigator.waitUntilNav2Active()
    print("Nav2 is active! Ready to navigate.")

    initial_pose = create_pose_stamped(navigator, 0.0, 0.0, 0.0)
    navigator.setInitialPose(initial_pose)
    
    time.sleep(2)

    waypoints = [
        (2.0, 0.0, 0.0),       
        (2.0, 2.0, math.pi/2), 
        (0.0, 2.0, math.pi),   
        (0.0, 0.0, 0.0)        
    ]
    
    for i, (x, y, theta) in enumerate(waypoints):
        print(f"Navigating to waypoint {i+1}: ({x}, {y}, {math.degrees(theta):.1f}°)")
        
        goal_pose = create_pose_stamped(navigator, x, y, theta)
        
        navigator.goToPose(goal_pose)
        
        while not navigator.isTaskComplete():
            feedback = navigator.getFeedback()
            if feedback:
                print(f"Distance remaining: {feedback.distance_remaining:.2f} meters")
            time.sleep(0.5)
        
        result = navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            print(f"Successfully reached waypoint {i+1}!")
        elif result == TaskResult.CANCELED:
            print(f"Navigation to waypoint {i+1} was canceled")
        elif result == TaskResult.FAILED:
            print(f"Failed to reach waypoint {i+1}")
        else:
            print(f"Navigation to waypoint {i+1} completed with unknown result")
        
        time.sleep(1)
    
    print("Navigation sequence completed!")

    navigator.lifecycleShutdown()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
