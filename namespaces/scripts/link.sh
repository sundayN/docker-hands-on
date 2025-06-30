#!/bin/bash
container_ids=$(docker ps -q)

for container_id in $container_ids
do
    pid=$(docker inspect -f '{{.State.Pid}}' ${container_id})
    
    mkdir -p /var/run/netns/
    ln -sfT /proc/$pid/ns/net /var/run/netns/$container_id
    
    echo "Created symlink for container: $container_id"
done