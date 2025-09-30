
<img src="media/tp8_logo.jpg"/>


# TP8: Autonomous Navigation Robot for the Visually Impaired 

This project simulates a mini robot in Gazebo designed to assist visually impaired students by following tactile paving on campus, providing them with a sense of direction.  The robot (TP8) will move alongside the visually impaired, providing building directions and obstacle alerts through auditory cues. TP8 utilizes a MobileNetV2-UNet deep learning CNN for tactile paving detection and employs ROS2 as the framework for robot control and navigation. The initial Nav2 setup provides a foundation for GPS-based waypoint navigation, with future work focused on full sensor fusion and path planning.


## Table of Contents
 
 - [Demo](#demo)
 
 - [Dataset](#dataset)

 - [Project structure](#project-structure)

 - [Technologies Used](#technologies-used)

 - [Future Work](#future-work)
 
 - [Contributors](#contributors)

 - [License](#license)
## Demo

The following demonstration shows tp8 performing key tasks on campus and in the simulated environment.

<p align="center">
<img src="media/demo.gif" alt="demovideo" width="800" />
</p>



**The [demo](https://github.com/hala-aj/tp8-autonomous-navigation-robot/blob/main/media/demo.mp4) highlights:**
- Real-time tactile paving detection using the deep learning model, generating movement instructions.  
- Live image feed from the robot’s camera.  
- Robot following tactile paving in the simulated campus environment.  
- Robot trajectory shown relative to the map, with odom and map frames visualized in **RViz**.

## Dataset

The [Roboflow Tactile Pavement Dataset](https://universe.roboflow.com/susam/tactile-pavement), comprising labeled images of tactile paving patterns in diverse environments, served as a resource for detection.


<p align="center">
<img src="media/tp_dataset.png" alt="tp dataset" width="700" />
</p>

To enhance model robustness and tailor it to our campus setting, we created a custom dataset from images of our university’s tactile paving. These, alongside the initial dataset, were used for training and validation to ensure reliable detection in the simulation environment.




## Technologies Used
### Simulation



The simulation environment was designed to replicate the university campus and its tactile paving system. It integrates 3D modeling, physics, and real-time sensor testing to create a realistic platform for validation and testing.
- **Blender**: used to model the environment, create collision meshes, and apply textures.
- **Gazebo**: chosen for its seamless ROS2 integration, physics-based simulation, and real-time sensor plugin testing.

<p align="center">
<img src="media/campus_reference.jpeg" alt="campus reference image" height="400"/>
</p>
<p align="center">
 <strong><em>
  Reference photo of the university campus used to model tactile paving and pathways in the simulation.
 </em></strong>
</p>

<p align="center">
<img src="media/top_view.png" alt="blender top view" width="700"/>
</p>
<p align="center">
 <strong><em>
  Top-down view of the Blender environment showing tactile paving placement and overall layout.
 </em></strong>
</p>

<p align="center">
<img src="media/side_view.png" alt="blender side view" width="700"/>
</p>
<p align="center">
 <strong><em>
  Side view displaying the proportions and elevation of tactile paving and surrounding structures.
 </em></strong>
</p>

<p align="center">
<img src="media/blender_collision.png" alt="collision meshes in blender" height="400"/>
</p>
<p align="center">
 <strong><em>
  Simplified collision meshes for tactile paving ridges and tree bases were created in Blender—chosen over Gazebo’s basic native tools for its superior precision and modeling flexibility—and exported as .stl files to reduce computational load in Gazebo.
 </em></strong>
</p>


<p align="center">
<img src="media/gazebo_collision.jpeg" alt="gazebo simulation" width="700"/>
</p>
<p align="center">
 <strong><em>
   Final Gazebo simulation with textured environment and imported collision meshes for realistic robot navigation testing.
 </em></strong>
</p>


### ROS2 (Robot Operating System)

ROS2 Humble served as the backbone of the project by providing a modular communication framework built on DDS, ensuring reliable real-time data exchange between nodes. Its publish–subscribe model allowed independent components such as perception, navigation, and control to integrate seamlessly.


<p align="center">
<img src="media/tf_tree.png" alt="tf tree" height="300"/>
</p>
<p align="center">
 <strong><em>
   Transform tree showing how different robot components are connected in ROS2.
 </em></strong>
</p>


<p align="center">
<img src="media/tp8_tfs.png" alt="RViz Transforms" height="300"/>
</p>
<p align="center">
 <strong><em>
   Visualization of robot's coordinate frames in RViz
 </em></strong>
</p>

### Computer Vision

TP8 uses deep learning–based image segmentation to detect tactile paving and guide navigation.  

- **Semantic segmentation** was used to detect tactile paving at the pixel level, ensuring precise path guidance.  

- Several encoder–decoder CNN architectures were tested:
        
    *(Original U-Net, MobileNetV2 U-Net, Tiny U-Net, DeepLabV3 MobileNetV2, EfficientNetB0 U-Net)*
- **MobileNetV2 U-Net** was chosen for deployment, as it achieved the best balance between accuracy **(93.57%)**, overlap metrics **(IoU: 0.7674, Dice: 0.9200)**, and computational efficiency.  

<p align="center">
<img src="https://idiotdeveloper.com/wp-content/uploads/2021/01/u-net-architecture-1536x1023.png" alt="Unet architecture" height="500"/>
</p>
<p align="center">
 <strong><em>
  U-Net encoder–decoder structure with skip connections, forming the foundation of TP8’s segmentation model
 </em></strong>
</p>

- Designed for deployment on resource-constrained hardware **(Raspberry Pi 4 with 4GB RAM)**, requiring lightweight yet accurate models capable of real-time inference. 
- Utilized **OpenCV** and **TensorFlow/Keras** for model training and testing with [this dataset](#dataset)



## Project Structure

    ├──camera_pkg
    ├──communication_pkg
    ├──navigation_pkg
    ├──sensor_fusion_pkg
    ├──sys_coordinator_pkg
    ├──tp8_bringup
    └──tp8_description     
1. [camera_pkg](https://github.com/hala-aj/tp8-autonomous-navigation-robot/tree/main/camera_pkg): runs the tactile paving segmentation model, processes camera input, and generates `cmd_vel` movement commands

2. [communication_pkg](https://github.com/hala-aj/tp8-autonomous-navigation-robot/tree/main/communication_pkg) ***(not yet implemented)***: interfaces with a mobile app to receive user input and pass navigation goals into the system

3. [navigation_pkg](https://github.com/hala-aj/tp8-autonomous-navigation-robot/tree/main/navigation_pkg): contains Nav2 initial configurations and map setup for robot navigation

4. [sensor_fusion_pkg](https://github.com/hala-aj/tp8-autonomous-navigation-robot/tree/main/sensor_fusion_pkg) ***(in progress)***: collects and fuses sensor inputs (GPS, IMU, ultrasonic) to provide reliable data for the navigation stack

5. [sys_coordinator_pkg](https://github.com/hala-aj/tp8-autonomous-navigation-robot/tree/main/sys_coordinator_pkg) ***(not yet implemented)***: implements lifecycle management to ensure all nodes and sensors are initialized correctly

6. [tp8_bringup](https://github.com/hala-aj/tp8-autonomous-navigation-robot/tree/main/tp8_bringup): includes launch files, RViz configurations, simulation worlds with models, textures, and collision meshes necessary to initialize the simulation and spawn TP8

7. [tp8_description](https://github.com/hala-aj/tp8-autonomous-navigation-robot/tree/main/tp8_description): defines the robot’s URDF (links and joints), incorporates [TurtleBot3 Waffle Pi](https://github.com/ROBOTIS-GIT/turtlebot3/blob/humble/turtlebot3_description/meshes/bases/waffle_pi_base.stl) meshes, and specifies sensors, transforms, and collision models


## Future Work

- Mobile app for destination input (**communication_pkg**)  
- Lifecycle management for orderly initialization of nodes (**sys_coordinator_pkg**)  
- Proper integration of sensor data for navigation (**sensor_fusion_pkg**)  
- Full integration of costmaps, behavior trees, and GPS waypoints in **Nav2 stack**  
- Hardware deployment for real-world testing on tactile paving paths  
## Contributors
*This project was developed by:*

**Mazen Alobeid** (click [here](https://github.com/Mazen-9) for github profile)
    
[![linkedin](https://img.shields.io/badge/linkedin-b6d7a8?style=for-the-badge&logo=linkedin&logoColor=black)](https://www.linkedin.com/in/mazen-alobeid/)

**Hala Alajrad** (click [here](https://github.com/hala-aj) for github profile)
    
[![linkedin](https://img.shields.io/badge/linkedin-a2c4c9?style=for-the-badge&logo=linkedin&logoColor=black)](https://www.linkedin.com/in/hala-alajrad/)


## License

[MIT](https://github.com/hala-aj/tp8-autonomous-navigation-robot?tab=MIT-1-ov-file)

