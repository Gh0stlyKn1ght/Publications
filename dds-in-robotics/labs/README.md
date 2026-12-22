# DDS in Robotics | Signal Yard lab kit
Juan Carlos Nevarez (Gh0stlyKn1ght) • https://github.com/Gh0stlyKn1ght

The lab kit accompanies the illustrated learning edition. Use only your own isolated VM or private lab network. Do not connect actuators or reuse production credentials.

* native.py: chapter 02, needs Python Cyclone DDS in a separate venv.
* latched.py: chapter 06, needs sourced ROS 2 Jazzy and std_msgs/rclpy.
* bench.py: chapter 09, needs sourced ROS 2 Jazzy and std_msgs/rclpy. Same Linux host only for latency; use one writer, matching counts, adequate trial time. Each reader overwrites its CSV output unless you set --output.
* budget.py: chapters 11-12, standard Python; no ROS required.
* lab-log.md: copy for each experiment.
* policy-note.md: follow-up to chapter 16.

The scripts are instructional, not certified real-time tooling. Syntax and offline calculations were checked at editorial build time. ROS and Cyclone DDS runtime execution requires your installed lab environment; no physical or ROS runtime results are claimed. Always follow the official documentation for your installed versions. The source URLs are collected in the book.

* keyed.py: native DDS key/instance lab (06B); uses the same venv as native.py.
