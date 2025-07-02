# Docker Networking Deep Dive

## Introduction

Docker networking builds directly on Linux network namespaces (covered in the prerequisite lab). Docker creates network namespaces for each container and uses various networking components like virtual Ethernet pairs (veth), bridges, and iptables rules to provide connectivity. This lab explores how Docker implements networking and how containers communicate.

## Understanding Docker's Default Bridge Network

### Examining Docker's Bridge Network Components

Docker creates a virtual bridge called `docker0` by default, similar to the manual bridge creation in our namespace lab. Let us create 

```sh
ip link add docker0 type bridge
```

List all networks Docker manages

```sh
docker network ls
```
You will see the bridge network we created listed.

Check network interfaces on host to see `docker0`

```sh
ip link
```

Note that the state of the network is `DOWN`.  This is because nothing is currently connected to the network

Check IP addressing on host to see `docker0`'s IP address

```sh
ip addr
```

Look at network namespaces - note that Docker namespaces have cryptic names

```sh
ip netns
```

Get detailed information about a container including its network settings
Replace <<UUID>> with an actual container ID

```sh
docker inspect <<UUID>>
```

## Container Creation and Network Setup

Start a new nginx container - Docker automatically connects it to bridge network

```sh
docker container run nginx
```

Check network namespaces again - notice a new namespace appeared

```sh
ip netns
```

Look at the network interfaces on the host to see the new veth pair

```sh
ip link
```

## Examining Container Networking

List interfaces on the host to identify the container's `veth` endpoint

```sh
ip link
```

Example of how to inspect network interfaces in a specific container namespace
Replace `b3165c10a92b` with your actual container's namespace ID

```sh
ip -n b3165c10a92b link
```

# List the network namespaces again to identify a container's namespace

```sh
ip netns
b3165c10a92b  # This is a container's network namespace ID
```

# Inspect IP addresses assigned to interfaces in the container namespace

```sh
ip addr -n b3165c10a92b
```

## Container Network Connectivity Testing

Attempt to access nginx directly via its container IP
This works from the host but not from external networks

```sh
curl http://172.17.0.3:80
```

```sh
# Example of failed connectivity from outside the host
curl http://172.17.0.3:80
curl: (7) Failed to connect... No route to host
```

Command to run nginx with a published port
The -p flag maps host port 8080 to container port 80

```sh
docker container run -p 8080:80 nginx
```

# After port publishing, direct container access from host still works
curl http://172.17.0.3:80
Welcome to nginx!

## Understanding Port Publishing and NAT

Example of how a manual iptables rule would look for port forwarding
(Docker creates these automatically when you use -p flag)

```sh
iptables \
    –t nat \
    -A PREROUTING \
    -j DNAT \
    --dport 8080 \
    --to-destination 80
```

The actual iptables rules Docker creates for port publishing
This redirects traffic from host port 8080 to container port 80

```sh
iptables \
    –t nat \
    -A DOCKER \
    -j DNAT \
    --dport 8080 \
    --to-destination 172.17.0.3:80
```

View all NAT rules to see how Docker implements port publishing

```sh
iptables -nvL -t nat
```

## Custom Docker Networks

### Creating Custom Bridge Networks

Create a user-defined bridge network

```sh
docker network create my_network
```

Run containers on the custom network

```sh
docker run --network=my_network --name=container1 nginx
docker run --network=my_network --name=container2 nginx
```

Test connectivity (containers can reach each other by name)

```sh
docker exec container1 ping container2
```

### Other Network Types

1. **Host Network**: shares host's network namespace

    ```sh
    docker run --network=host nginx
    ```

1. **None Network**: container has no external connectivity

    ```sh
    docker run --network=none nginx
    ```

1. **Overlay Network**: for multi-host communication in Swarm

    ```sh
    docker network create --driver=overlay multi_host_network
    ```

## Cleaning Up

Stop and remove containers

```sh
docker container stop $(docker container ls -q)
docker container rm $(docker container ls -aq)
```

Remove custom networks

```sh
docker network rm my_network
```
