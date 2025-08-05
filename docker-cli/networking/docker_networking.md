# Docker Networking Deep Dive

## Introduction

Docker networking builds directly on Linux network namespaces (covered in the prerequisite lab). Docker creates network namespaces for each container and uses various networking components like virtual Ethernet pairs (veth), bridges, and iptables rules to provide connectivity. This lab explores how Docker implements networking and how containers communicate.

## Lab Objectives

By the end of this lab, you will:

- Understand Docker's default bridge network architecture
- Learn how to access and inspect container network namespaces
- Test container connectivity and understand network isolation
- Configure port publishing and understand Docker's NAT implementation
- Create custom networks and utilize DNS resolution between containers

## Part 1: Docker's Default Bridge Network

When you install Docker, it automatically creates a virtual bridge interface called `docker0`, which serves as the default network for containers.

### 1.1 Examining Docker's Networks

```sh
# List all networks Docker manages
docker network ls
```

You'll see the default "bridge" network along with "host" and "none" networks that Docker creates automatically.

### 1.2 Inspecting the Docker Bridge Interface

```sh
# View the docker0 bridge interface
ip link show docker0

# Check IP addressing for docker0
ip addr show docker0
```

The `docker0` bridge typically gets an IP address from the 172.17.0.0/16 subnet (e.g., 172.17.0.1), and Docker assigns IPs from this range to containers.

## Part 2: Container Network Namespaces

Docker creates a separate network namespace for each container, but doesn't create symlinks in `/var/run/netns/` by default.

### 2.1 Creating a Test Container

```sh
# Start a new nginx container
docker container run -d --name my-nginx nginx
```

### 2.2 Accessing Container Namespaces

Docker doesn't register container namespaces with the `ip netns` command by default:

```sh
# This shows no Docker container namespaces
sudo ip netns
```

To access container namespaces, you need to create symlinks, a [handy script](./scripts/link_ns.sh) has been created.

Execute the script:

```sh
sudo chmod +x link_ns.sh
sudo ./link_ns.sh
```

## Part 3: Examining Container Network Configuration

### 3.1 Inspecting Container Interfaces

After linking the namespace, you can use standard network namespace tools:

```sh
# View interfaces inside the container namespace
sudo ip netns exec my-nginx ip link

# Check IP addresses inside the container
sudo ip netns exec my-nginx ip addr

# Examine routing inside the container
sudo ip netns exec my-nginx ip route
```

### 3.2 Using Docker Commands for Network Inspection

Docker provides its own ways to examine container networking:

```sh
# Get container IP address
docker inspect my-nginx --format '{{.NetworkSettings.IPAddress}}'
# Output example: 172.17.0.2

# Look at network interfaces inside the container
docker exec my-nginx ip addr

# Examine routing inside the container
docker exec my-nginx ip route
```

### 3.3 Understanding the Connection to the Host

```sh
# On the host, look for veth interfaces connected to the bridge
ip link | grep veth
```

Each veth interface on the host is paired with an eth0 interface inside a container.

## Part 4: Container Network Connectivity

### 4.1 Testing Container Connectivity from the Host

```sh
# Get container IP
CONTAINER_IP=$(docker inspect my-nginx --format '{{.NetworkSettings.IPAddress}}')

# Access nginx from the host
curl http://$CONTAINER_IP:80
```

This works because the host is connected to the `docker0` bridge.

### 4.2 Understanding Container IP Isolation

Container IPs from the default bridge are not accessible from outside the Docker host:

```sh
# From another machine (would fail)
curl http://172.17.0.2:80
# Connection refused or no route to host
```

### 4.3 Port Publishing

To make services accessible from outside, we need to publish ports:

```sh
# Start a container with a published port
docker container run -d -p 8080:80 --name nginx-published nginx

# Access the service via the host's IP address or localhost
curl http://localhost:8080
```

## Part 5: Understanding Docker's NAT

Docker uses iptables to implement port publishing:

### 5.1 Examining NAT Rules

```sh
# View Docker's DNAT rules for port publishing
sudo iptables -t nat -L DOCKER -n

# View MASQUERADE rules for outbound connections
sudo iptables -t nat -L POSTROUTING -n
```

You'll see rules like:
```
DNAT       tcp  --  0.0.0.0/0            0.0.0.0/0            tcp dpt:8080 to:172.17.0.2:80
MASQUERADE  all  --  172.17.0.0/16        0.0.0.0/0
```

## Part 6: Custom Docker Networks

The default bridge network has limitations:

- No automatic DNS resolution by container name
- All containers share the same network
- Limited configuration options

User-defined networks solve these issues.

### Exercise: Container Name Resolution with Custom Networks

In this exercise, you'll create a custom network and see how containers can communicate by name.

#### Step 1: Create a custom network

```sh
docker network create my_app_network
```

#### Step 2: Launch containers on the custom network

Start a web server

```sh
docker run -d --name web --network my_app_network nginx
```

Start a container with ping utility

```sh
docker run -d --name client --network my_app_network alpine sleep 1000
```

#### Step 3: Test name resolution and connectivity

Connect to the client container

```sh
docker exec -it client sh
```

Run some commands insde the container

```sh
# Ping the web server by name
ping web

# Try to curl the web server by name
apk add --no-cache curl
curl http://web:80

# Exit the container
exit
```

#### Step 4: Compare with default bridge network

Create containers on the default bridge

```sh
docker run -d --name web_default nginx
docker run -d --name client_default alpine sleep 1000
```

Log on to the default client

```sh
docker exec -it client_default sh
```

Try to ping by name

```sh
ping web_default
# ping: bad address 'web_default'
exit
```

#### Key Takeaways:

1. Custom networks provide automatic DNS resolution using container names
2. This enables service discovery without hardcoded IPs
3. Custom networks also provide better isolation between different applications
4. Container names function as hostnames within the network

## Part 7: Other Network Types

Docker supports several network types for different use cases:

### 7.1 Host Network

```sh
docker run --network host nginx
```

- Container shares the host's network namespace
- No network isolation
- No port mapping needed
- Highest performance

### 7.2 None Network

```sh
docker run --network none alpine
```

- No network connectivity
- Only loopback interface
- For secure, isolated workloads

### 7.3 Overlay Network

```sh
# For Docker Swarm
docker network create --driver overlay my-overlay-network
```

- Multi-host container networking
- Used with Docker Swarm

### 7.4 Macvlan and IPvlan

For special cases where containers need direct access to the physical network. 

- [**Macvlan Network**](https://docs.docker.com/engine/network/tutorials/macvlan/): Gives containers their own MAC address on your physical network. May require promiscuous mode on your network interface.
- **IPvlan Network**: Similar to Macvlan but shares MAC address while having unique IP addresses. Has less broadcasting overhead than Macvlan

## Cleanup

```sh
# Stop and remove all containers
docker container stop $(docker container ls -q)
docker container rm $(docker container ls -aq)

# Remove custom networks
docker network rm my_app_network
```

## Summary

In this lab, you learned:

- How Docker creates and manages container network namespaces
- Methods for inspecting container networking
- How Docker uses NAT and port publishing
- Benefits of custom networks and container name resolution
- Different network types for various use cases

## More titorials

[Docs.Docker: Networking with standalone containers](https://docs.docker.com/engine/network/tutorials/standalone/)
