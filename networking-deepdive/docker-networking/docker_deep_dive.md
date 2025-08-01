# Docker Networking Deep Dive

## Introduction

Docker networking builds directly on Linux network namespaces (covered in the prerequisite lab). Docker creates network namespaces for each container and uses various networking components like virtual Ethernet pairs (veth), bridges, and iptables rules to provide connectivity. This lab explores how Docker implements networking and how containers communicate.

## Understanding Docker's Default Bridge Network

When you install Docker, it automatically creates a virtual bridge interface called `docker0`, which serves as the default network for containers. Let's examine the components of Docker's default bridge network:

```sh
# List all networks Docker manages
docker network ls
```

You'll see the default "bridge" network along with "host" and "none" networks that Docker creates automatically.

### Inspecting the Docker Bridge Interface

Check network interfaces on your host to see the `docker0` bridge that Docker creates:

```sh
ip link show docker0
```

This bridge interface acts as a virtual switch for containers. When no containers are running, you may see the state as `DOWN`. Once containers connect to it, the state becomes `UP`.

Check the IP addressing that Docker assigns to the bridge:

```sh
ip addr show docker0
```

The `docker0` bridge typically gets an IP address from the 172.17.0.0/16 subnet (e.g., 172.17.0.1), and Docker assigns IPs from this range to containers.

### Container Namespaces and Network Isolation

Docker creates a separate network namespace for each container. These namespaces have cryptic names based on the container ID:

```sh
# List network namespaces (may require sudo)
sudo ip netns
```

Note: If you don't see any namespaces listed, it's because Docker doesn't create symlinks in `/var/run/netns/`. You can find container namespaces through:

```sh
# Run the script from the scripts folder to access container namespaces
sudo ./scripts/link.sh

# This script will:
# 1. Find the first running container
# 2. Access its network namespace through the container's PID
# 3. Create a symlink in /var/run/netns/
# 4. Display network interfaces in the container namespace
sudo ip netns
```

You can get detailed information about a container including its network settings:

```sh
# Replace CONTAINER_ID with an actual container ID
docker inspect CONTAINER_ID
```

### Container Creation and Network Setup

Start a new nginx container - Docker automatically connects it to bridge network

```sh
docker container run -d --name my-nginx nginx
```

Check network namespaces again - notice a new namespace appeared

```sh
#Add all cont
sudo ./scripts/link.sh
ip netns
```

Look at the network interfaces on the host to see the new veth pair

```sh
ip link
```

### Examining Container Networking

List interfaces on the host to identify the container's `veth` endpoint

```sh
ip link
```

Example of how to inspect network interfaces in a specific container namespace
Replace `b3165c10a92b` with your actual container's namespace ID

```sh
ip -n b3165c10a92b link
```

#### List the network namespaces again to identify a container's namespace

```sh
ip netns
b3165c10a92b  # This is a container's network namespace ID
```

#### Inspect IP addresses assigned to interfaces in the container namespace

```sh
ip addr -n b3165c10a92b
```

### Inspecting networking using `docker exec`

```sh
docker container run -d --name my-nginx nginx
# Get container IP address and network details
docker inspect my-nginx --format '{{.NetworkSettings.IPAddress}}'
# Output example: 172.17.0.2

# Look at network interfaces inside the container
docker exec my-nginx ip addr
# Output will show eth0 with the container's IP address

# Examine routing inside the container
docker exec my-nginx ip route
# Output shows default route through docker0 bridge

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

After port publishing, direct container access from host still works

```sh
curl http://172.17.0.3:8080
Welcome to nginx!
```

## Understanding Port Publishing and NAT

When you publish a port with `-p`, Docker sets up NAT rules using iptables. Here's what happens:

```sh
docker container run -d -p 8080:80 --name nginx-published nginx
```

Now you can access the container from outside the host:

```sh
# On host or remotely
curl http://localhost:8080
# Should show the nginx welcome page
```

Example of how a manual iptables rule would look for port forwarding
(Docker creates these automatically when you use -p flag)

```sh
# View Docker's NAT rules (DNAT for incoming connections)
sudo iptables -t nat -L DOCKER -n
```

You'll see rules like this:

```sh
╰─○ sudo iptables -t nat -L DOCKER -n                              
Chain DOCKER (2 references)
target     prot opt source               destination         
RETURN     all  --  0.0.0.0/0            0.0.0.0/0           
DNAT       tcp  --  0.0.0.0/0            0.0.0.0/0            tcp dpt:8080 to:172.17.0.5:80
```

This redirects traffic from host port 8080 to container port 80 on the container IP.

Docker also sets up MASQUERADE rules for outbound connections from containers:

```sh
# View Docker's MASQUERADE rules (SNAT for outgoing connections)
sudo iptables -t nat -L POSTROUTING -n
```

You will see

```sh
╰─○ sudo iptables -t nat -L POSTROUTING -n
Chain POSTROUTING (policy ACCEPT)
target     prot opt source               destination         
MASQUERADE  all  --  172.17.0.0/16        0.0.0.0/0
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

## Other Network Types

Beyond the default bridge network, Docker provides several network types to suit different requirements:

### Host Network

The host network removes network isolation between the container and the Docker host:

```sh
docker run --network host nginx
```

- Containers use the host's networking directly
- Maximum performance (no network translation)
- Possible port conflicts with the host
- Not suitable for multi-tenant environments

### None Network

The none network gives containers no external network connectivity:

```sh
docker run --network none alpine
```

- Container has only loopback interface
- Useful for isolated computation tasks
- No external connectivity whatsoever

### Overlay Network

Enables communication between containers across multiple Docker hosts:

```sh
docker network create --driver overlay my-overlay-network
```

- Used with Docker Swarm or custom cluster solutions
- Facilitates multi-host container networking
- Supports encrypted communication options

### Macvlan Network

Gives containers their own MAC address on your physical network:

```sh
docker network create -d macvlan --subnet=192.168.0.0/24 --gateway=192.168.0.1 -o parent=eth0 my-macvlan-net
```

- Makes containers appear as physical devices on your network
- Useful for legacy applications that monitor network traffic
- May require promiscuous mode on your network interface

### IPvlan Network

Similar to Macvlan but shares MAC address while having unique IP addresses:

```sh
docker network create -d ipvlan --subnet=192.168.0.0/24 --gateway=192.168.0.1 -o parent=eth0 my-ipvlan-net
```

- Good for environments with MAC filtering
- Less broadcasting overhead than Macvlan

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
