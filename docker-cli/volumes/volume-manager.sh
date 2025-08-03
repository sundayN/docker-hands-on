#!/bin/bash

# Create a volume
create_volume() {
  echo "Creating volume: $1"
  docker volume create "$1"
}

# List all volumes with details
list_volumes() {
  echo "Listing all volumes:"
  docker volume ls
  
  echo -e "\nVolume details:"
  for vol in $(docker volume ls --format "{{.Name}}"); do
    echo -e "\nVolume: $vol"
    docker volume inspect "$vol" | grep "Mountpoint\|Name\|Driver"
    size=$(docker run --rm -v "$vol":/vol alpine sh -c "du -sh /vol | cut -f1")
    echo "Approximate size: $size"
  done
}

# Clean unused volumes
clean_volumes() {
  echo "Cleaning unused volumes:"
  docker volume prune -f
}

# Main menu
case "$1" in
  create)
    create_volume "$2"
    ;;
  list)
    list_volumes
    ;;
  clean)
    clean_volumes
    ;;
  *)
    echo "Usage: $0 {create|list|clean} [volume_name]"
    exit 1
    ;;
esac
