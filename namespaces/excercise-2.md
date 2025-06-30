# Network Namespaces in Linux: Hands-on Lab

## Introduction

Building on the direct connection approach from Exercise 1, this exercise introduces a more sophisticated and practical networking pattern: the bridge network. Bridge networks are virtual switches that allow multiple network namespaces to communicate through a central connection point, similar to how physical computers connect through a network switch. This network topology is exactly what Docker uses for its default bridge network mode, where containers can communicate with each other and optionally with the outside world. By manually creating and configuring a bridge network between namespaces, you'll gain insight into how container orchestration platforms implement multi-container networking. This approach scales better than direct connections, as each new namespace only needs one connection to the bridge rather than connections to every other namespace.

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

## Cleanup for Second Exercise

Remove all resources created in this lab:

```sh
ip netns del red
ip netns del blue
ip link del veth-red-br # This should also delete veth-red
ip link del veth-blue-br # This should also delete veth-blue
ip link set dev v-net-0 down
brctl delbr v-net-0
```
