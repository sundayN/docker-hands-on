# Network Namespaces in Linux: Hands-on Lab

## Introduction

In this hands-on exercise, you'll learn how to create and configure network namespaces manually to understand the underlying mechanics of container networking. By connecting two namespaces directly through virtual Ethernet (veth) pairs, you'll gain practical experience with the same technology that powers container communication.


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
