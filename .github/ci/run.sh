#!/usr/bin/env bash
# Builds the workspace inside the CI image and runs the tests the matrix covers.
set -euo pipefail

# ROS setup scripts read unset variables.
set +u
source "/opt/ros/${ROS_DISTRO}/setup.bash"
set -u

cd /ws

echo "::group::Toolchain"
echo "ROS_DISTRO=${ROS_DISTRO}"
python3 -c 'import cantools; print("cantools", cantools.__version__)'
echo "::endgroup::"

colcon build --symlink-install --base-paths src/rosidl_candb

set +u
source install/setup.bash
set -u

echo "::group::Functional tests"
colcon test \
  --event-handlers console_cohesion+ \
  --return-code-on-test-failure
colcon test-result --all --verbose
echo "::endgroup::"
