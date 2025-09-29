# ros imports
import os
import rclpy
from rclpy.node import Node
from cv_bridge import CvBridge
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Image, CameraInfo
from ament_index_python.packages import get_package_share_directory

# image processing imports
import cv2
import numpy as np
import tensorflow as tf
from collections import deque
import time

FRAME_SIZE = (128, 128)
THRESHOLD = 0.5
MIN_AREA = 300
TEMPORAL_WINDOW = 3

# getting model from the share directory
package_share_directory = get_package_share_directory('camera_pkg')

MODEL_PATH = os.path.join(package_share_directory, 'resource', 'model_float16.tflite')

class VelocityCommand:
    def __init__(self, linear=0.0, angular=0.0):
        self.linear = linear
        self.angular = angular
    def __str__(self):
        return f"linear: {self.linear:.2f} m/s, angular: {self.angular:.2f} rad/s"

def preprocess_frame(frame, target_size=FRAME_SIZE):
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame_resized = cv2.resize(frame_rgb, target_size)
    return frame_resized / 255.0

# post processing
mask_buffer = deque(maxlen=TEMPORAL_WINDOW)
def post_process(output, min_area=MIN_AREA):
    blurred = cv2.GaussianBlur(output, (5, 5), 0)
    binary_mask = (blurred > THRESHOLD).astype(np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    cleaned = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_CLOSE, kernel)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(cleaned, connectivity=8)
    filtered_mask = np.zeros_like(cleaned)
    for i in range(1, num_labels):
        if stats[i, cv2.CC_STAT_AREA] >= min_area:
            filtered_mask[labels == i] = 1

    mask_buffer.append(filtered_mask)
    avg_mask = np.mean(mask_buffer, axis=0)
    smoothed_mask = (avg_mask > 0.5).astype(np.uint8)

    return smoothed_mask * 255

# navigation logic
def get_navigation_commands(segmented_mask, frame_shape):
    h, w = segmented_mask.shape

    contours, _ = cv2.findContours(segmented_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return VelocityCommand(0.0, 0.0)

    largest_contour = max(contours, key=cv2.contourArea)
    M = cv2.moments(largest_contour)
    if M["m00"] == 0:
        return VelocityCommand(0.0, 0.0)

    x, y, box_w, box_h = cv2.boundingRect(largest_contour)
    cx = int(M["m10"] / M["m00"])
    cy = int(M["m01"] / M["m00"])

    center_x = w // 2

    if cx < center_x:
        target_x = min(x + box_w + int(w * 0.17), w - 1)
    else:
        target_x = max(x - int(w * 0.17), 0)

    dx = target_x - center_x
    norm_dx = dx / (w / 2)

    linear_speed = 0.15
    angular_speed = -norm_dx * 0.4
    angular_speed = np.clip(angular_speed, -0.5, 0.5)

    return VelocityCommand(linear=linear_speed, angular=angular_speed)

# load model
interpreter = tf.lite.Interpreter(model_path=MODEL_PATH)
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

 # processes image frames and outputs velocity command
def process_frame(frame):
    preprocessed = preprocess_frame(frame)
    input_tensor = np.expand_dims(preprocessed, axis=0).astype(np.float32)

    start_time = time.time()
    interpreter.set_tensor(input_details[0]['index'], input_tensor)
    interpreter.invoke()
    prediction = interpreter.get_tensor(output_details[0]['index'])
    end_time = time.time()

    raw_output = prediction[0, :, :, 0]
    segmented_mask = post_process(raw_output)

    segmented_resized = cv2.resize(segmented_mask, (frame.shape[1], frame.shape[0]))
    nav_cmd = get_navigation_commands(segmented_resized, frame.shape)

    inference_time = end_time - start_time
    return nav_cmd, inference_time

class ImageProcessingNode(Node):
    def __init__(self):
        super().__init__("image_processing_node")
        self.bridge = CvBridge()
        self.subscription_image = self.create_subscription(Image, "/depth_camera_tp8/image_raw", self.image_callback, 10)
        self.subscription_camera_info = self.create_subscription(CameraInfo, "/depth_camera_tp8/camera_info", self.camera_info_callback, 10)

        # publishes to /cmd_vel
        self.publisher_velocity = self.create_publisher(Twist, "/cmd_vel", 10)


    def camera_info_callback(self, msg):
        pass

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            nav_cmd, time = process_frame(frame)
            x = nav_cmd.linear
            z = nav_cmd.angular

            cmd_msg = Twist()
            cmd_msg.linear.x = x
            cmd_msg.angular.z = z

            self.publisher_velocity.publish(cmd_msg)
            self.get_logger().info(f"Published: {x}, Inference time: {time} seconds")
        except Exception as e:
            self.get_logger().error(f"Error processing image: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = ImageProcessingNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == "__main__":
    main()
