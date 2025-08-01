#!/bin/bash
# Script to clean up Docker container namespace links

# For each running container
for CONTAINER in $(docker ps -q); do
    # Get container name
    NAME=$(docker inspect --format '{{.Name}}' $CONTAINER | sed 's/\///')
    # Remove the symlink if it exists
    if [ -L "/var/run/netns/$NAME" ]; then
        sudo rm "/var/run/netns/$NAME"
        echo "Removed link for container $NAME"
    fi
done

# Also check for any remaining links from containers that might have stopped
for LINK in $(find /var/run/netns -type l 2>/dev/null || true); do
    LINKNAME=$(basename "$LINK")
    sudo rm "$LINK"
    echo "Removed orphaned link $LINKNAME"
done

echo "All container namespace links have been removed"