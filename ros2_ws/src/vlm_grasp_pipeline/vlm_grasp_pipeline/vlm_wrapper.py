import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, PointCloud2
from sensor_msgs_py import point_cloud2 as pc2
from cv_bridge import CvBridge
from transformers import pipeline
from PIL import Image as PILImage
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from std_msgs.msg import Header
import math
import cv2

class VlmGraspNode(Node):
    def __init__(self):
        super().__init__('vlm_grasp_node')
        
        print("[DEBUG] node started")
        
        self.bridge = CvBridge()
        self.is_processing = False
        
        print("[DEBUG] loading model")
        self.detector = pipeline(task="zero-shot-object-detection", model="google/owlvit-base-patch32")
            
        self.target_objects = ["shape", "item", "object", "block"]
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
        
        print("[DEBUG] waiting")

    def image_callback(self, msg):
        if self.is_processing:
            return
            
        self.is_processing = True
        print("[DEBUG] frame grabbed")
        
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            
            # save camera view to check the angle
            cv2.imwrite("debug_camera_view_angled.jpg", cv_image)
            print("[DEBUG] saved angled picture to disk")

            pil_image = PILImage.fromarray(cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB))
            
            print("[DEBUG] running ai prediction")
            predictions = self.detector(pil_image, candidate_labels=self.target_objects)
            print(f"[DEBUG] ai output: {predictions}")
            
            for pred in predictions:
                if pred['score'] > 0.001:
                    self.latest_box = pred['box']
                    print(f"[DEBUG] target found: {pred['label']}")
                    break 
        except Exception as e:
            print(f"[ERROR] vision failed: {e}")
            
        self.is_processing = False

    def pc_callback(self, msg):
        if self.latest_box is None:
            return
            
        print("[DEBUG] projecting cloud")
        try:
            xmin = int(self.latest_box['xmin'])
            ymin = int(self.latest_box['ymin'])
            xmax = int(self.latest_box['xmax'])
            ymax = int(self.latest_box['ymax'])
            
            self.latest_box = None
            
            cloud_data = list(pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=False))
            width = msg.width
            
            cropped_points = []
            
            for v in range(ymin, ymax):
                for u in range(xmin, xmax):
                    index = v * width + u
                    if index < len(cloud_data):
                        pt = cloud_data[index]
                        if not math.isnan(pt[0]):
                            cropped_points.append([pt[0], pt[1], pt[2]])
                            
            if not cropped_points:
                print("[DEBUG] crop empty")
                return
                
            header = Header()
            header.stamp = self.get_clock().now().to_msg()
            header.frame_id = msg.header.frame_id
            
            cropped_msg = pc2.create_cloud_xyz32(header, cropped_points)
            self.cropped_pub.publish(cropped_msg)
            print("[DEBUG] cloud published")
            
        except Exception as e:
            print(f"[ERROR] cloud failed: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = VlmGraspNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()