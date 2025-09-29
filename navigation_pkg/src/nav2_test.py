#!/usr/bin/env python3
import rclpy
import time
from rclpy.node import Node
from nav2_simple_commander.robot_navigator import BasicNavigator
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped
from sensor_msgs.msg import NavSatFix
import tf_transformations
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy


class GPSNavigator(Node):
    def __init__(self):
        super().__init__("gps_navigator")
        self.navigator = BasicNavigator()

        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
    
        self.initial_pose_pub = self.create_publisher(
            PoseWithCovarianceStamped,
            '/initialpose',
            qos_profile
        )

        self.gps_sub = self.create_subscription(
            NavSatFix,
            '/odometry/local',
            self.gps_callback,
            10
        )

        self.latest_gps = None
        self.get_logger().info("GPS navigator initialized")

    def gps_callback(self, msg):
        self.latest_gps = msg
        if msg.status.status >= 0:
            self.get_logger().info(f"THIS IS THE GPS INFORMATION: {msg}")

    def set_initial_pose_direct(self, x=0.0, y=0.0, yaw=0.0):
        # converting angles into quaternions
        q_x, q_y, q_z, q_w = tf_transformations.quaternion_from_euler(0.0, 0.0, yaw)
        
        initial_pose = PoseWithCovarianceStamped()
        initial_pose.header.frame_id = 'map'
        initial_pose.header.stamp = self.get_clock().now().to_msg()
        
        # setting positions
        initial_pose.pose.pose.position.x = x
        initial_pose.pose.pose.position.y = y
        initial_pose.pose.pose.position.z = 0.0
        
        # setting orientation
        initial_pose.pose.pose.orientation.x = q_x
        initial_pose.pose.pose.orientation.y = q_y
        initial_pose.pose.pose.orientation.z = q_z
        initial_pose.pose.pose.orientation.w = q_w

        covariance = [
            0.1, 0.0, 0.0, 0.0, 0.0, 0.0,  
            0.0, 0.1, 0.0, 0.0, 0.0, 0.0,  
            0.0, 0.0, 0.1, 0.0, 0.0, 0.0,  
            0.0, 0.0, 0.0, 0.1, 0.0, 0.0,  
            0.0, 0.0, 0.0, 0.0, 0.1, 0.0,  
            0.0, 0.0, 0.0, 0.0, 0.0, 0.1   
        ]
        initial_pose.pose.covariance = covariance

        self.get_logger().info(f"Setting initial pose: x={x}, y={y}, yaw={yaw}")
        self.initial_pose_pub.publish(initial_pose)

        time.sleep(1.0)

    def wait_for_nav2_active(self, timeout=60.0):
        self.get_logger().info("Waiting for Nav2 to become active...")
        
        start_time = time.time()
        while (time.time() - start_time) < timeout:
            try:
                if self.navigator._waitForNodeToActivate('controller_server') and \
                   self.navigator._waitForNodeToActivate('planner_server') and \
                   self.navigator._waitForNodeToActivate('map_server') and \
                   self.navigator._waitForNodeToActivate('behavior_server') and \
                   self.navigator._waitForNodeToActivate('waypoint_follower') and \
                   self.navigator._waitForNodeToActivate('velocity_smoother') and \
                   self.navigator._waitForNodeToActivate('bt_navigator'):
                    self.get_logger().info("Nav2 is active!")
                    return True
            except Exception as e:
                self.get_logger().warn(f"Exception while waiting for Nav2: {e}")
            
            time.sleep(1.0)
        
        self.get_logger().warn("Timeout waiting for Nav2 to become active")
        return False

    def navigate_to_pose(self, x, y, yaw=0.0):
        goal_pose = PoseStamped()
        goal_pose.header.frame_id = 'map'
        goal_pose.header.stamp = self.navigator.get_clock().now().to_msg()
        
        goal_pose.pose.position.x = x
        goal_pose.pose.position.y = y
        goal_pose.pose.position.z = 0.0
        
        q_x, q_y, q_z, q_w = tf_transformations.quaternion_from_euler(0.0, 0.0, yaw)
        goal_pose.pose.orientation.x = q_x
        goal_pose.pose.orientation.y = q_y
        goal_pose.pose.orientation.z = q_z
        goal_pose.pose.orientation.w = q_w
        
        self.get_logger().info(f"Navigating to: x={x}, y={y}, yaw={yaw}")
        self.navigator.goToPose(goal_pose)
        
        i = 0
        while not self.navigator.isTaskComplete():
            i += 1
            feedback = self.navigator.getFeedback()
            if feedback and i % 5 == 0:
                self.get_logger().info(f'Distance remaining: {feedback.distance_remaining:.2f} meters')
            time.sleep(1)
        
        result = self.navigator.getResult()
        
        SUCCEEDED = 0
        CANCELED = 1
        FAILED = 2
        
        if result == SUCCEEDED:
            self.get_logger().info('Navigation succeeded!')
            return True
        elif result == CANCELED:
            self.get_logger().info('Navigation was canceled!')
            return False
        elif result == FAILED:
            self.get_logger().info('Navigation failed!')
            return False
        else:
            self.get_logger().info(f'Unknown navigation result: {result}')
            return False


def main():
    rclpy.init()

    try:
        gps_nav = GPSNavigator()
        gps_nav.set_initial_pose_direct(x=0.2, y=0.2, yaw=0)

        # if gps_nav.wait_for_nav2_active():
            
        gps_nav.get_logger().info("starting navigation...")
        waypoint = (4.0, 3.0, 1.0)
        gps_nav.get_logger().info(f"Going to the following waypoint {waypoint}")
        success = gps_nav.navigate_to_pose(*waypoint)
        if not success:
            gps_nav.get_logger().error("failed to reach waypoint")

        time.sleep(2)

        gps_nav.get_logger().info("Navigation sequence completed!")
        # else:
        #     gps_nav.get_logger().error("Nav2 failed to become active")

    except KeyboardInterrupt:
        gps_nav.get_logger().info("Navigation interrupted by user")
    
    finally:
        gps_nav.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
