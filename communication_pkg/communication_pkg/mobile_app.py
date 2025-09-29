#!/usr/bin/env python
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MobileAppNode(Node):
# initializing node and publishing to the "destination" topic
    def __init__(self):
        super().__init__("mobile_app")
        self.declare_parameter("building", "E3")
        self.publisher_ = self.create_publisher(String, "destination", 10)
        self.timer_ = self.create_timer(5.0, self.send_destination)
        self.get_logger().info("MobileAppNode started... Sending destination ...")

    def send_destination(self):
        destination = self.get_parameter("building").value
        msg = String()
        msg.data = destination
        self.publisher_.publish(msg)
        self.get_logger().info("Published destination: %s" % msg.data)

def main(args=None):
    rclpy.init(args=args)
    node = MobileAppNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()
