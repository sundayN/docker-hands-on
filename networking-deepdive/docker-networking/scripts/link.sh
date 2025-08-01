#!/bin/bash
#!/bin/bash
# Make Docker container namespaces available to ip netns

# Ensure the netns directory exists
sudo mkdir -p /var/run/netns

# For each running container
for CONTAINER in $(docker ps -q); do
  # Get container name
  NAME=$(docker inspect --format '{{.Name}}' $CONTAINER | sed 's/\///')
  # Get container PID
  PID=$(docker inspect --format '{{.State.Pid}}' $CONTAINER)
  # Link namespace to make it visible to ip netns
  sudo ln -sf /proc/$PID/ns/net /var/run/netns/$NAME
  echo "Linked container $NAME namespace to /var/run/netns/$NAME"
done

# Verify namespaces are now visible
echo "Available namespaces:"
sudo ip netns