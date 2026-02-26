# Hybrid Robotic Grasping Pipeline

A ROS 2 pipeline for robotic manipulation, combining multiple perception strategies (Color Filtering / VLM) with dual grasping calculation methods (Classic PCA / Deep Learning Inference).

## Overview

This project provides a complete simulation environment in Gazebo, featuring a depth camera and target objects. It bypasses synthetic data limitations (due to the use of gazepo for this experimental use case) by offering a deterministic HSV perception wrapper alongside the experimental Zero-Shot VLM (OwlViT) approach. 

The resulting 2D bounding boxes are projected onto organized 3D PointClouds to extract the spatial geometry of the target. The isolated point cloud is then fed into either a classic mathematical node (PCA) or an AI inference node (GraspNet) to compute the optimal approach vector and gripping poses. The system is designed for direct integration with MoveIt 2.

## Architecture

* **Simulation:** Gazebo world with a depth camera, spawning targets and a basic URDF robotic arm setup.
* **Perception Layer:**
  * `hsv_wrapper`: Deterministic object detection using HSV color masking.
  * `vlm_wrapper`: Experimental zero-shot text-to-bbox detection using HuggingFace OwlViT.
* **Grasping Layer:**
  * `classic_grasp`: Computes object centroid and primary axis using Principal Component Analysis (PCA).
  * `ai_grasp`: PyTorch-based node utilizing neural networks (GraspNet) to evaluate multiple grasp hypotheses and assign confidence scores.
* **Visualization:** RViz2 integration to display isolated 3D geometries and generated grasp pose vectors (MarkerArrays).

## Installation & Requirements

* ROS 2 Humble
* PyTorch (`torch`, `torchvision`)
* OpenCV (`cv_bridge`)
* HuggingFace Transformers
* FastRTPS Middleware (Required for large PointCloud2 payloads)

## Quick Start

Always set the middleware to FastRTPS in your terminal to prevent packet loss:
```bash
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp