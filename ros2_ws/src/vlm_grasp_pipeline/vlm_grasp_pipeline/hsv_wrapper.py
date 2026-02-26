import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, PointCloud2
from sensor_msgs_py import point_cloud2 as pc2
from cv_bridge import CvBridge
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from std_msgs.msg import Header
import numpy as np
import cv2

class ObjectDetectorNode(Node):
    def __init__(self):
        super().__init__('object_detector_node')
        
        self.bridge = CvBridge()
        self.is_processing = False
        self.latest_box = None
        
        custom_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )
        
        self.image_sub = self.create_subscription(
            Image,
            '/camera/camera_sensor/image_raw',
            self.image_callback,
            custom_qos
        )
        
        self.pc_sub = self.create_subscription(
            PointCloud2,
            '/camera/camera_sensor/points',
            self.pc_callback,
            custom_qos
        )
        
        self.cropped_pub = self.create_publisher(
            PointCloud2,
            '/cropped_cloud',
            1
        )
        
        self.get_logger().info("node started")

    def image_callback(self, msg):
        if self.is_processing:
            return
            
        self.is_processing = True
        
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            hsv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)
            
            # create lower red mask
            lower_red_first = np.array([0, 100, 100])
            upper_red_first = np.array([10, 255, 255])
            mask_first = cv2.inRange(hsv_image, lower_red_first, upper_red_first)
            
            # create upper red mask
            lower_red_second = np.array([170, 100, 100])
            upper_red_second = np.array([180, 255, 255])
            mask_second = cv2.inRange(hsv_image, lower_red_second, upper_red_second)
            
            # combine masks
            full_mask = cv2.bitwise_or(mask_first, mask_second)
            contours, _ = cv2.findContours(full_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if contours:
                largest_contour = max(contours, key=cv2.contourArea)
                x, y, w, h = cv2.boundingRect(largest_contour)
                
                self.latest_box = {
                    'xmin': x,
                    'ymin': y,
                    'xmax': x + w,
                    'ymax': y + h
                }
                self.get_logger().info("target detected")
        except Exception as e:
            self.get_logger().error(str(e))
            
        self.is_processing = False

    def pc_callback(self, msg):
        if self.latest_box is None:
            return
            
        try:
            xmin = int(self.latest_box['xmin'])
            ymin = int(self.latest_box['ymin'])
            xmax = int(self.latest_box['xmax'])
            ymax = int(self.latest_box['ymax'])
            
            self.latest_box = None
            
            # map raw memory buffer
            dt = np.dtype({
                'names': ['x', 'y', 'z'],
                'formats': ['<f4', '<f4', '<f4'],
                'offsets': [0, 4, 8],
                'itemsize': msg.point_step
            })
            
            structured_array = np.ndarray(
                shape=(msg.width * msg.height,),
                dtype=dt,
                buffer=msg.data
            )
            
            # extract coordinates
            cloud_array = np.column_stack((
                structured_array['x'],
                structured_array['y'],
                structured_array['z']
            ))
            
            # map 2d bounding box to 1d array indices based on camera resolution
            camera_width = 640
            
            indices = []
            for v in range(ymin, ymax):
                start_idx = v * camera_width + xmin
                end_idx = v * camera_width + xmax
                indices.extend(range(start_idx, end_idx))
                
            cropped_region = cloud_array[indices]
            
            # remove invalid points
            valid_points = cropped_region[~np.isnan(cropped_region).any(axis=1)]
            
            if valid_points.size == 0:
                return
                
            header = Header()
            header.stamp = self.get_clock().now().to_msg()
            header.frame_id = msg.header.frame_id
            
            # publish direct numpy array
            cropped_msg = pc2.create_cloud_xyz32(header, valid_points)
            self.cropped_pub.publish(cropped_msg)
            self.get_logger().info("cloud published")
            
        except Exception as e:
            self.get_logger().error(str(e))

def main(args=None):
    rclpy.init(args=args)
    node = ObjectDetectorNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()