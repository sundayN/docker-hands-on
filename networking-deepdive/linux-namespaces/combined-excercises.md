# Network Namespaces in Linux: Hands-on Lab

## Introduction

Network namespaces are a key feature in Linux that provides network isolation. They're fundamental to how container networking works in Docker, Kubernetes, and other containerization technologies. Each namespace has its own network stack, including network interfaces, routing tables, firewall rules, and more.

## Exercise 1: Creating Basic Network Namespace Connectivity

### Step 1: Create network namespaces

Create two separate network namespaces named `red` and `blue`

```sh
ip netns add red
ip netns add blue
```

### Step 2: Create virtual Ethernet (veth) pairs

Create a virtual Ethernet pair - think of this as a virtual network cable
One end will go to the `red` namespace, the other to the `blue` namespace

```sh
ip link add veth-red type veth peer name veth-blue
```

### Step 3: Assign each veth interface to its namespace

Move each end of the "network cable" to its respective namespace

```sh
ip link set veth-red netns red
ip link set veth-blue netns blue
```

### Step 4: Configure IP addresses

Assign IP addresses to each end of the connection

```sh
ip -n red addr add 192.168.1.1 dev veth-red
ip -n blue addr add 192.168.1.2 dev veth-blue
```

### Step 5: Verify IP configuration

Check that the IP addresses were properly assigned

```sh
ip -n red addr
ip -n blue addr
```

### Step 6: Activate the interfaces

Bring the network interfaces up (activate them)

```sh
ip -n red link set veth-red up
ip -n blue link set veth-blue up
```

### Step 7: Enable loopback interfaces

The loopback interface is important for many applications to function correctly

```sh
ip -n red link set lo up
ip -n blue link set lo up
```

### Step 8: Configure routing

Add default routes so the namespaces know how to route traffic

```sh
ip netns exec red ip route add default via 192.168.1.1 dev veth-red
ip netns exec blue ip route add default via 192.168.1.2 dev veth-blue
```


## Testing Connectivity

You can test connectivity between namespaces with:

```sh
ip netns exec red ping 192.168.1.2
ip netns exec blue ping 192.168.1.1
```

## Cleanup for First Exercise

Remove the namespaces and clean up resources

```sh
ip netns del red
ip netns del blue
ip link del v-net-0    # Note: This might fail if v-net-0 doesn't exist yet
iptables -t nat -D POSTROUTING 1  # Note: This might fail if the rule doesn't exist
```

## Exercise 2: Creating a Bridge Network

### Step 1: Recreate the namespaces

```sh
ip netns add red
ip netns add blue
```

### Step 2: Create veth pairs with bridge-specific naming

Create veth pairs with one end for the namespace and one for the bridge

```sh
ip link add veth-red type veth peer name veth-red-br
ip link add veth-blue type veth peer name veth-blue-br
```

### Step 3: Add interfaces to namespaces

```sh
ip link set veth-red netns red
ip link set veth-blue netns blue
```

### Step 4: Configure IP addresses in the namespaces

Note the subnet mask /24 which allows for more hosts on the network

```sh
ip -n red addr add 192.168.15.2/24 dev veth-red
ip -n blue addr add 192.168.15.3/24 dev veth-blue
```

### Step 5: Create and configure a bridge

Create a bridge interface (virtual switch)

```sh
brctl addbr v-net-0
ip link set dev v-net-0 up
```

### Step 6: Connect the veth interfaces to the bridge

```sh
ip link set veth-red-br up
ip link set veth-blue-br up
```

Connect the veth interfaces to the bridge (missing command)

```sh
brctl addif v-net-0 veth-red-br
brctl addif v-net-0 veth-blue-br
```

### Step 7: Assign an IP to the bridge (optional, for host connectivity)

```sh
ip addr add 192.168.15.1/24 dev v-net-0
```

## Testing Connectivity in Bridge Setup

Test connectivity between namespaces:

```sh
ip netns exec red ping 192.168.15.3
ip netns exec blue ping 192.168.15.2
```

Also test connectivity to bridge:

```sh
ip netns exec red ping 192.168.15.1
ip netns exec blue ping 192.168.15.1
```

## Additional Exercises

### Exercise 3: Enable Internet Access for Namespaces

To provide internet access to namespaces:

1. Enable IP forwarding:

    ```sh
    sysctl -w net.ipv4.ip_forward=1
    ```

2. Add NAT rule:

    ```sh
    iptables -t nat -A POSTROUTING -s 192.168.15.0/24 -j MASQUERADE
    ```

3. Add default route in namespaces:

    ```sh
   ip netns exec red ip route add default via 192.168.15.1
   ip netns exec blue ip route add default via 192.168.15.1
    ```

4. Test internet connectivity:

    ```sh
    ip netns exec red ping 8.8.8.8
    ```

### Exercise 4: Using Network Namespaces for Process Isolation

Run a web server in the red namespace:

```sh
ip netns exec red python -m http.server 8080
```

Access it from the blue namespace:

```sh
ip netns exec blue curl 192.168.15.2:8080
```

## Final Cleanup

Remove all resources created in this lab:

```sh
ip netns del red
ip netns del blue
ip link del veth-red-br # This should also delete veth-red
ip link del veth-blue-br # This should also delete veth-blue
ip link set dev v-net-0 down
brctl delbr v-net-0
```
