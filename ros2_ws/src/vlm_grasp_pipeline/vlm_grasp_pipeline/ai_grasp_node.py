import os
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2 as pc2
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point
import numpy as np
import torch
from ament_index_python.packages import get_package_share_directory

# import network architecture from the ros 2 package namespace
from vlm_grasp_pipeline.graspnet import GraspNet

class AIGraspNode(Node):
    def __init__(self):
        super().__init__('ai_grasp_node')
        
        self.sub = self.create_subscription(
            PointCloud2, 
            '/cropped_cloud', 
            self.cloud_callback, 
            1
        )
        self.marker_pub = self.create_publisher(MarkerArray, '/ai_grasp_markers', 1)
        
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # load model weights using absolute package path
        self.net = GraspNet().to(self.device)
        pkg_path = get_package_share_directory('vlm_grasp_pipeline')
        weights_path = os.path.join(pkg_path, 'weights', 'checkpoint.tar')
        self.net.load_state_dict(torch.load(weights_path))
        self.net.eval()

    def cloud_callback(self, msg):
        cloud_data = pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)
        points = np.array(list(cloud_data), dtype=np.float32)
        
        if points.shape[0] < 256:
            return

        indices = np.random.choice(points.shape[0], 256, replace=False)
        sampled_points = points[indices, :]
        
        cloud_tensor = torch.tensor(sampled_points).unsqueeze(0).to(self.device)
        
        # run forward pass
        with torch.no_grad():
            predictions = self.net({'point_clouds': cloud_tensor})
            
            # update keys based on actual model output format
            centroid = predictions['best_translation'][0].cpu().numpy()
            best_vector = predictions['best_vector'][0].cpu().numpy()
        
        self.publish_best_grasp(centroid, best_vector, msg.header.frame_id)

    def publish_best_grasp(self, centroid, vector, frame_id):
        marker_array = MarkerArray()
        marker = Marker()
        marker.header.frame_id = frame_id
        marker.ns = "best_grasp"
        marker.id = 0
        marker.type = Marker.ARROW
        marker.action = Marker.ADD
        
        # define arrow geometry
        start_point = Point()
        start_point.x = float(centroid[0] - vector[0] * 0.15)
        start_point.y = float(centroid[1] - vector[1] * 0.15)
        start_point.z = float(centroid[2] - vector[2] * 0.15)
        
        end_point = Point()
        end_point.x = float(centroid[0])
        end_point.y = float(centroid[1])
        end_point.z = float(centroid[2])
        
        marker.points = [start_point, end_point]
        
        # define visual thickness
        marker.scale.x = 0.01
        marker.scale.y = 0.02
        marker.scale.z = 0.02
        
        # define color
        marker.color.r = 0.0
        marker.color.g = 1.0
        marker.color.b = 0.0
        marker.color.a = 1.0
        
        marker_array.markers.append(marker)
        self.marker_pub.publish(marker_array)

def main(args=None):
    rclpy.init(args=args)
    node = AIGraspNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()