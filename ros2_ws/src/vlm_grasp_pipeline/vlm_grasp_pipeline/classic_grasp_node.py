#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2 as pc2
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point
import numpy as np

class ClassicGraspNode(Node):
    def __init__(self):
        super().__init__('classic_grasp_node')
        
        self.sub = self.create_subscription(
            PointCloud2, 
            '/cropped_cloud', 
            self.cloud_callback, 
            1
        )
        self.marker_pub = self.create_publisher(MarkerArray, '/grasp_markers', 1)

    def cloud_callback(self, msg):
        cloud_data = pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True)
        points = np.array(list(cloud_data), dtype=np.float32)
        
        if points.shape[0] < 10:
            return

        # find object center
        centroid = np.mean(points, axis=0)
        centered_points = points - centroid
        
        # find object orientation using pca
        covariance_matrix = np.cov(centered_points, rowvar=False)
        eigenvalues, eigenvectors = np.linalg.eigh(covariance_matrix)
        
        primary_vector = eigenvectors[:, np.argmax(eigenvalues)]
        
        self.publish_marker(centroid, primary_vector, msg.header.frame_id)

    def publish_marker(self, centroid, vector, frame_id):
        marker_array = MarkerArray()
        marker = Marker()
        marker.header.frame_id = frame_id
        marker.ns = "classic_grasp"
        marker.id = 0
        marker.type = Marker.ARROW
        marker.action = Marker.ADD
        
        start_point = Point()
        start_point.x = float(centroid[0])
        start_point.y = float(centroid[1])
        start_point.z = float(centroid[2])
        
        end_point = Point()
        end_point.x = float(centroid[0] + vector[0] * 0.15)
        end_point.y = float(centroid[1] + vector[1] * 0.15)
        end_point.z = float(centroid[2] + vector[2] * 0.15)
        
        marker.points = [start_point, end_point]
        
        marker.scale.x = 0.01
        marker.scale.y = 0.02
        marker.scale.z = 0.02
        
        marker.color.r = 1.0
        marker.color.g = 0.0
        marker.color.b = 0.0
        marker.color.a = 1.0
        
        marker_array.markers.append(marker)
        self.marker_pub.publish(marker_array)

def main(args=None):
    rclpy.init(args=args)
    node = ClassicGraspNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()