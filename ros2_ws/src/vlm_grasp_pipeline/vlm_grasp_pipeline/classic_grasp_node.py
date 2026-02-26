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
def pc_callback(self, msg):
        if self.latest_box is None:
            return
            
        try:
            xmin = int(self.latest_box['xmin'])
            ymin = int(self.latest_box['ymin'])
            xmax = int(self.latest_box['xmax'])
            ymax = int(self.latest_box['ymax'])
            
            self.latest_box = None
            
            # create exact pixel coordinates to extract
            uvs = []
            for v in range(ymin, ymax):
                for u in range(xmin, xmax):
                    uvs.append([u, v])
            
            # read only the pixels inside the bounding box
            cloud_data = pc2.read_points(msg, field_names=("x", "y", "z"), skip_nans=True, uvs=uvs)
            
            # convert directly to list since it is a small subset
            points_list = list(cloud_data)
            
            if not points_list:
                return
                
            valid_points = np.array(points_list, dtype=np.float32)
            
            header = Header()
            header.stamp = self.get_clock().now().to_msg()
            header.frame_id = msg.header.frame_id
            
            # publish the correct geometry
            cropped_msg = pc2.create_cloud_xyz32(header, valid_points.tolist())
            self.cropped_pub.publish(cropped_msg)
            
        except Exception as e:
            self.get_logger().error(str(e))
            
def main(args=None):
    rclpy.init(args=args)
    node = ClassicGraspNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()