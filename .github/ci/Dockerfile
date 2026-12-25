# One image per (ROS distro, cantools version) pair. The workflow passes both as
# build arguments; to run an entry by hand:
#
#   docker build -f .github/ci/Dockerfile -t rosidl-candb-ci .
#   docker run --rm rosidl-candb-ci
#
# ROS_DISTRO picks the base image. CANTOOLS_VERSION=system keeps the cantools
# release that rosdep installs; any other value pins that release with pip.
# The workflow pins one release per distro, because the pinned release must
# run on the Python that the distro ships.
ARG ROS_DISTRO=humble
FROM ros:${ROS_DISTRO}

ARG ROS_DISTRO
ARG CANTOOLS_VERSION=system
ENV DEBIAN_FRONTEND=noninteractive
ENV PIP_BREAK_SYSTEM_PACKAGES=1

# Toolchain shared by every matrix entry. Package dependencies come from
# rosdep below, so package.xml stays the only list to maintain.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      build-essential \
      cmake \
      git \
      python3-colcon-common-extensions \
      python3-pip \
      python3-rosdep

# Not every base image ships a rosdep database, and init is not idempotent.
RUN rosdep init 2>/dev/null || true \
 && rosdep update --rosdistro "${ROS_DISTRO}"

WORKDIR /ws

# The test entrypoint changes rarely, so it gets its own layer.
COPY .github/ci/run.sh /usr/local/bin/run-ci
RUN chmod +x /usr/local/bin/run-ci

COPY . src/rosidl_candb

RUN . "/opt/ros/${ROS_DISTRO}/setup.sh" \
 && rosdep install --from-paths src --ignore-src --rosdistro "${ROS_DISTRO}" -y \
 && rm -rf /var/lib/apt/lists/*

# The system entry keeps what rosdep installed, whatever the Python package
# index serves at image build time. Any other value replaces it with that
# pinned release. --ignore-installed is needed because pip refuses to
# uninstall a copy it did not create.
RUN if [ "${CANTOOLS_VERSION}" != "system" ]; then \
      pip3 install --no-cache-dir --ignore-installed "cantools==${CANTOOLS_VERSION}"; \
    fi

ENTRYPOINT ["/usr/local/bin/run-ci"]
