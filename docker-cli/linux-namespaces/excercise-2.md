# Network Namespaces in Linux: Hands-on Lab

## Introduction

Building on the direct connection approach from Exercise 1, this exercise introduces a more sophisticated and practical networking pattern: the bridge network. Bridge networks are virtual switches that allow multiple network namespaces to communicate through a central connection point, similar to how physical computers connect through a network switch. This network topology is exactly what Docker uses for its default bridge network mode, where containers can communicate with each other and optionally with the outside world. By manually creating and configuring a bridge network between namespaces, you'll gain insight into how container orchestration platforms implement multi-container networking. This approach scales better than direct connections, as each new namespace only needs one connection to the bridge rather than connections to every other namespace.

## Exercise 2: Creating a Bridge Network

### Step 1: Recreate the namespaces

```sh
sudo ip netns add red
sudo ip netns add blue
```

### Step 2: Create veth pairs with bridge-specific naming

Create veth pairs with one end for the namespace and one for the bridge

```sh
sudo ip link add veth-red type veth peer name veth-red-br
sudo ip link add veth-blue type veth peer name veth-blue-br
```

### Step 3: Add interfaces to namespaces

```sh
sudo ip link set veth-red netns red
sudo ip link set veth-blue netns blue
```

### Step 4: Configure IP addresses in the namespaces

Note the subnet mask /24 which allows for more hosts on the network

```sh
sudo ip -n red addr add 192.168.20.2/24 dev veth-red
sudo ip -n blue addr add 192.168.20.3/24 dev veth-blue
```

### Step 5: Create and configure a bridge

Create a bridge interface (virtual switch)

```sh
# sudo dnf install bridge-utils -y
sudo brctl addbr v-net-0
sudo ip link set dev v-net-0 up
```

### Step 6: Connect the veth interfaces to the bridge

```sh
sudo ip -n red link set veth-red up
sudo ip -n blue link set veth-blue up
sudo ip link set veth-red-br master v-net-0
```

Connect the veth interfaces to the bridge (missing command)

```sh
sudo brctl addif v-net-0 veth-red-br
sudo brctl addif v-net-0 veth-blue-br
```

### Step 7: Assign an IP to the bridge (optional, for host connectivity)

```sh
sudo ip addr add 192.168.15.1/24 dev v-net-0
```

## Testing Connectivity in Bridge Setup

Test connectivity between namespaces:

```sh
sudo ip netns exec red ping 192.168.20.3
sudo ip netns exec blue ping 192.168.20.2
```

Also test connectivity to bridge:

```sh
sudo ip netns exec red ping 192.168.20.1
sudo ip netns exec blue ping 192.168.20.1
```

## Routing outside the network

### Step 1: Check the current routing table in the namespace

First, check the current routing table in the namespace to understand what routes exist:

```sh
sudo ip netns exec red route
# or more detailed output with
sudo ip netns exec red ip route show
```

### Step 2: Configure default gateway for the namespace

Add a default route in the namespace that points to the bridge interface. This tells the namespace to send all external traffic through the bridge:

```sh
sudo ip netns exec red ip route add default via 192.168.20.1
```

### Step 3: Enable IP forwarding on the host

Enable IP forwarding at the system level to allow the host to forward packets between interfaces:

```sh
# Check current forwarding status
sudo sysctl net.ipv4.ip_forward

# Enable forwarding
sudo sysctl -w net.ipv4.ip_forward=1

# To make the change permanent
echo "net.ipv4.ip_forward=1" | sudo tee /etc/sysctl.d/99-ip-forward.conf
sudo sysctl -p /etc/sysctl.d/99-ip-forward.conf
```

### Step 4: Configure NAT using firewalld (AlmaLinux's default firewall)

AlmaLinux uses firewalld by default. Here's how to configure NAT with it:

```sh
# Check current firewall zones
sudo firewall-cmd --get-active-zones

# Add the bridge interface to the internal zone
sudo firewall-cmd --permanent --zone=internal --add-interface=v-net-0

# Enable masquerading (NAT) in the public zone
sudo firewall-cmd --permanent --zone=public --add-masquerade

# Reload the firewall to apply changes
sudo firewall-cmd --reload

# Verify changes
sudo firewall-cmd --get-active-zones
sudo firewall-cmd --zone=public --query-masquerade
```

### Step 5: Test connectivity to the outside world

Now you can test if your namespace can reach external addresses:

```sh
# Test ping to an external IP (Google's DNS)
sudo ip netns exec red ping 8.8.8.8
```

### Alternative: Configure NAT using iptables directly

If you prefer using iptables directly or if firewalld is not available:

```sh
# Enable NAT for traffic from our namespace subnet
sudo iptables -t nat -A POSTROUTING -s 192.168.20.0/24 -j MASQUERADE

# Optional: Save iptables rules to persist after reboot
sudo iptables-save | sudo tee /etc/iptables/rules.v4
```

### Step 6: Port Forwarding (Optional)

If you want to forward external traffic to a service in your namespace:

```sh
# Forward external port 80 to the 'red' namespace
sudo iptables -t nat -A PREROUTING -i <external_interface> -p tcp --dport 80 -j DNAT --to-destination 192.168.20.2:80

# For firewalld
sudo firewall-cmd --permanent --zone=public --add-forward-port=port=80:proto=tcp:toaddr=192.168.20.2:toport=80
sudo firewall-cmd --reload
```

## Understanding NAT for Namespaces

NAT (Network Address Translation) is crucial for allowing your isolated namespaces to communicate with the outside world. Here's how it works:

```mermaid
graph TD
    A[External Network] <-->|Physical Interface eth0| B[Host: AlmaLinux]
    B <-->|NAT/IP Masquerade| C[Bridge v-net-0: 192.168.20.1]
    C <-->|veth-red-br| D[Namespace 'red': 192.168.20.2]
    C <-->|veth-blue-br| E[Namespace 'blue': 192.168.20.3]
```

1. **Outgoing Traffic Flow**:
   - Packet originates from a namespace (e.g., 'red' with IP 192.168.20.2)
   - Packet goes through the namespace's veth interface to the bridge
   - The host performs NAT, replacing the source IP with its external IP
   - The modified packet is sent out through the host's physical interface
   - Return traffic is tracked and reversed through the NAT

2. **Why NAT is Necessary**:
   - The 192.168.20.0/24 network is private and not routable on the internet
   - External systems wouldn't know how to route back to your namespaces
   - NAT allows your namespaces to "borrow" the host's IP address for external communication

3. **Debugging NAT Issues**:
   - Check that IP forwarding is enabled: `sysctl net.ipv4.ip_forward`
   - Verify NAT rules: `sudo iptables -t nat -L -v`
   - Test connectivity step by step (namespace → bridge → host → internet)
   - Check firewall logs: `sudo journalctl -u firewalld`

## Practice Exercise: Test and Verify External Connectivity

Let's run through a complete test to ensure our NAT setup works properly:

1. **Setup a simple web service in the namespace** (optional):

   ```sh
   # Install a minimal web server in the 'red' namespace
   sudo ip netns exec red python3 -m http.server 8080 &
   ```

2. **Verify basic connectivity within the network**:

   ```sh
   # Ping between namespaces
   sudo ip netns exec red ping -c 4 192.168.20.3  # ping blue namespace
   sudo ip netns exec blue ping -c 4 192.168.20.2  # ping red namespace
   ```

3. **Test external DNS resolution**:

   ```sh
   # Install basic tools if needed
   sudo ip netns exec red bash -c "ping -c 4 google.com"
   # If ping fails due to DNS, verify DNS configuration:
   sudo ip netns exec red cat /etc/resolv.conf
   # You may need to copy your host's DNS configuration:
   sudo mkdir -p /etc/netns/red
   sudo cp /etc/resolv.conf /etc/netns/red/
   ```

4. **Test external ping**:

   ```sh
   # Ping external IP addresses
   sudo ip netns exec red ping -c 4 8.8.8.8
   # If this works but DNS doesn't, it's a DNS configuration issue
   ```

5. **Check for packet flow through NAT**:

   ```sh
   # Watch NAT connections while pinging
   sudo watch -n 1 "iptables -t nat -L -v -n"
   # In another terminal:
   sudo ip netns exec red ping -c 10 8.8.8.8
   ```

## Troubleshooting External Connectivity Issues

If ping to external addresses isn't working from your namespace despite following the steps above, here's a comprehensive troubleshooting guide specifically for AlmaLinux:

### 1. Verify Interface Status

First, make sure all interfaces are up and correctly configured:

```sh
# Check namespace interface status
sudo ip netns exec red ip link
sudo ip netns exec red ip addr

# Check bridge and veth interfaces on the host
sudo ip link show dev v-net-0
sudo ip link show dev veth-red-br
sudo ip link show dev veth-blue-br
```

### 2. Verify IP Forwarding is Actually Working

IP forwarding might be disabled by other system settings:

```sh
# Check current setting
cat /proc/sys/net/ipv4/ip_forward

# If it's 0, enable it and check again
sudo sysctl -w net.ipv4.ip_forward=1
cat /proc/sys/net/ipv4/ip_forward

# Check if any other sysctl settings might be affecting it
sudo sysctl -a | grep -i forward
```

### 3. AlmaLinux-Specific Firewall Issues

AlmaLinux's firewalld might be blocking traffic. Try:

```sh
# Check if firewalld is running
sudo systemctl status firewalld

# Verify zones and rules
sudo firewall-cmd --list-all
sudo firewall-cmd --list-all --zone=public

# Verify masquerade is enabled
sudo firewall-cmd --zone=public --query-masquerade

# If unsure, temporarily disable firewalld (for testing only!)
sudo systemctl stop firewalld
# Try ping again while firewalld is stopped
```

### 4. SELinux Constraints

SELinux might be preventing packet forwarding:

```sh
# Check SELinux status
getenforce

# If it's Enforcing, try setting to permissive temporarily
sudo setenforce 0
# Try ping again, then restore with: sudo setenforce 1
```

### 5. Check Specific NAT Rules

Verify NAT rules are correctly set up:

```sh
# Check NAT table in iptables
sudo iptables -t nat -L POSTROUTING -v -n

# If no rules exist, add them manually
sudo iptables -t nat -A POSTROUTING -s 192.168.20.0/24 -j MASQUERADE

# Check if the rule appears now
sudo iptables -t nat -L POSTROUTING -v -n
```

### 6. Packet Routing Issues

The kernel might have routing issues:

```sh
# Check kernel routing table
sudo ip route show

# Check namespace routing
sudo ip netns exec red ip route show

# Make sure the default route exists in the namespace
sudo ip netns exec red ip route add default via 192.168.20.1
```

### 7. Network Interface Settings in Bridge

Interface configuration might be incorrect:

```sh
# Make sure bridge has IP
sudo ip addr show dev v-net-0

# If it doesn't have an IP, add it
sudo ip addr add 192.168.20.1/24 dev v-net-0

# Make sure bridge is up
sudo ip link set dev v-net-0 up

# Check bridge settings
sudo brctl show v-net-0
```

### 8. Use tcpdump to Watch Packets

Monitor packet flow to see where they're getting lost:

```sh
# On host, watch packets leaving the bridge
sudo tcpdump -i v-net-0 icmp

# In another terminal, ping from namespace
sudo ip netns exec red ping -c 4 8.8.8.8

# Then check packets on external interface
sudo tcpdump -i <your_external_interface> icmp
```

### 9. Complete Reset and Retry

If all else fails, try a clean reset:

```sh
# Clean up everything
sudo ip netns del red
sudo ip netns del blue
sudo ip link set dev v-net-0 down
sudo brctl delbr v-net-0

# Now follow the full setup process from scratch
# Make sure to use correct IP addresses throughout
```

### 10. AlmaLinux-Specific: Ensure Network Manager isn't Interfering

NetworkManager might be affecting your bridge:

```sh
# Check if NetworkManager is managing the bridge
nmcli device show v-net-0

# If it shows up, configure NetworkManager to ignore the bridge
sudo nmcli device set v-net-0 managed no

# Restart NetworkManager to apply changes
sudo systemctl restart NetworkManager
```

## Complete NAT Setup Guide for AlmaLinux 8/9

Here's a comprehensive, step-by-step process to set up NAT on AlmaLinux 8/9 that addresses all potential issues:

### Step 1: Install Required Packages

First, ensure all required tools are installed:

```sh
# Install required packages
sudo dnf install -y bridge-utils iptables-services tcpdump
```

### Step 2: Create Network Setup

Set up the network with correct IP addresses:

```sh
# Create namespaces
sudo ip netns add red
sudo ip netns add blue

# Create veth pairs
sudo ip link add veth-red type veth peer name veth-red-br
sudo ip link add veth-blue type veth peer name veth-blue-br

# Connect interfaces to namespaces
sudo ip link set veth-red netns red
sudo ip link set veth-blue netns blue

# Assign IP addresses in namespaces
sudo ip netns exec red ip addr add 192.168.20.2/24 dev veth-red
sudo ip netns exec blue ip addr add 192.168.20.3/24 dev veth-blue

# Create bridge
sudo brctl addbr v-net-0

# Connect veth ends to bridge
sudo brctl addif v-net-0 veth-red-br
sudo brctl addif v-net-0 veth-blue-br

# Set all interfaces up
sudo ip netns exec red ip link set dev veth-red up
sudo ip netns exec red ip link set dev lo up
sudo ip netns exec blue ip link set dev veth-blue up
sudo ip netns exec blue ip link set dev lo up
sudo ip link set dev veth-red-br up
sudo ip link set dev veth-blue-br up

# Assign IP to bridge and bring it up
sudo ip addr add 192.168.20.1/24 dev v-net-0
sudo ip link set dev v-net-0 up
```

### Step 3: Configure Routing in Namespaces

Set the default route in namespaces:

```sh
# Add default route in namespaces
sudo ip netns exec red ip route add default via 192.168.20.1
sudo ip netns exec blue ip route add default via 192.168.20.1
```

### Step 4: Set up DNS in Namespaces

Configure DNS resolution:

```sh
# Create namespace etc directories if they don't exist
sudo mkdir -p /etc/netns/red
sudo mkdir -p /etc/netns/blue

# Copy host resolv.conf to namespaces
sudo cp /etc/resolv.conf /etc/netns/red/
sudo cp /etc/resolv.conf /etc/netns/blue/
```

### Step 5: Enable IP Forwarding

Ensure forwarding is enabled and persistent:

```sh
# Enable IP forwarding
sudo sysctl -w net.ipv4.ip_forward=1

# Make it persistent
echo "net.ipv4.ip_forward=1" | sudo tee /etc/sysctl.d/99-ip-forward.conf
sudo sysctl -p /etc/sysctl.d/99-ip-forward.conf
```

### Step 6: Configure NAT with Both Methods

Set up NAT using both iptables and firewalld methods:

```sh
# Get your external interface name
EXTERNAL_IF=$(ip route get 8.8.8.8 | awk '{print $5}' | head -n1)
echo "Your external interface is: $EXTERNAL_IF"

# Method 1: Configure NAT with iptables directly
sudo iptables -t nat -A POSTROUTING -s 192.168.20.0/24 -o $EXTERNAL_IF -j MASQUERADE
sudo iptables -A FORWARD -i v-net-0 -o $EXTERNAL_IF -j ACCEPT
sudo iptables -A FORWARD -i $EXTERNAL_IF -o v-net-0 -m state --state RELATED,ESTABLISHED -j ACCEPT

# Save iptables rules (AlmaLinux way)
sudo iptables-save | sudo tee /etc/sysconfig/iptables

# Method 2: Configure with firewalld
sudo firewall-cmd --permanent --direct --passthrough ipv4 -t nat -A POSTROUTING -s 192.168.20.0/24 -o $EXTERNAL_IF -j MASQUERADE
sudo firewall-cmd --permanent --zone=public --add-masquerade
sudo firewall-cmd --reload
```

### Step 7: Verify NAT Setup

Verify the configuration:

```sh
# Check routes
sudo ip netns exec red ip route
sudo ip route

# Check NAT rules
sudo iptables -t nat -L -v
sudo firewall-cmd --zone=public --query-masquerade

# Test connectivity within network
sudo ip netns exec red ping -c 2 192.168.20.3

# Test external connectivity
sudo ip netns exec red ping -c 4 8.8.8.8
```

### Step 8: Troubleshoot if Needed

If it still doesn't work, try these steps:

```sh
# Check if packets are being forwarded
sudo ip netns exec red ping -c 1 8.8.8.8 &
sudo tcpdump -i $EXTERNAL_IF icmp -n

# Temporarily disable SELinux
sudo setenforce 0

# Check if the issue is with firewalld by stopping it temporarily
sudo systemctl stop firewalld
sudo ip netns exec red ping -c 4 8.8.8.8
sudo systemctl start firewalld  # Don't forget to start it again

# Check for dropped packets
sudo dmesg | grep DROP
```

This comprehensive guide should address all the issues that might be preventing ping from working from your network namespaces on AlmaLinux.

### Quick Reference: Most Common NAT Issues on AlmaLinux

| Issue | Check Command | Fix Command |
|-------|--------------|-------------|
| IP forwarding disabled | `cat /proc/sys/net/ipv4/ip_forward` | `sudo sysctl -w net.ipv4.ip_forward=1` |
| Missing default route in namespace | `sudo ip netns exec red ip route` | `sudo ip netns exec red ip route add default via 192.168.20.1` |
| No NAT rule | `sudo iptables -t nat -L POSTROUTING -n \| grep MASQUERADE` | `sudo iptables -t nat -A POSTROUTING -s 192.168.20.0/24 -j MASQUERADE` |
| SELinux blocking | `getenforce` | `sudo setenforce 0` (temporary) |
| Firewalld blocking | `sudo firewall-cmd --zone=public --query-masquerade` | `sudo firewall-cmd --permanent --zone=public --add-masquerade; sudo firewall-cmd --reload` |
| Interface down | `ip link show dev v-net-0` | `sudo ip link set dev v-net-0 up` |
| Bridge missing veth | `sudo brctl show v-net-0` | `sudo brctl addif v-net-0 veth-red-br` |

### One-Line Command to Fix Most Issues

If you're still having problems, this command combines the most common fixes:

```sh
# Quick fix for common issues (run as one command)
sudo sysctl -w net.ipv4.ip_forward=1 && \
sudo ip netns exec red ip route add default via 192.168.20.1 && \
sudo iptables -t nat -A POSTROUTING -s 192.168.20.0/24 -j MASQUERADE && \
sudo firewall-cmd --permanent --zone=public --add-masquerade && \
sudo firewall-cmd --reload && \
sudo ip link set dev v-net-0 up && \
sudo ip link set dev veth-red-br up && \
sudo ip link set dev veth-blue-br up && \
sudo ip netns exec red ip link set dev veth-red up
```

## Cleanup for Second Exercise

Remove all resources created in this lab:

```sh

sudo ip link del veth-red-br 
sudo ip link del veth-blue-br 
sudo ip link set dev v-net-0 down
sudo brctl delbr v-net-0
sudo ip netns del red
sudo ip netns del blue
```

## tldr

Setup Namespaces

```sh
sudo ip netns add red
sudo ip netns add blue

sudo ip link add veth-red type veth peer name veth-red-br
sudo ip link add veth-blue type veth peer name veth-blue-br

sudo ip link set veth-red netns red
sudo ip link set veth-blue netns blue

sudo ip -n red addr add 192.168.20.2/24 dev veth-red
sudo ip -n blue addr add 192.168.20.3/24 dev veth-blue

```

Turn on Bridge network

```sh

sudo brctl addbr v-net-0
sudo brctl addif v-net-0 veth-red-br
sudo brctl addif v-net-0 veth-blue-br

sudo ip -n red link set veth-red up
sudo ip -n blue link set veth-blue up
sudo ip link set veth-blue-br up
sudo ip link set veth-red-br up


sudo ip addr add 192.168.20.1/24 dev v-net-0
sudo ip link set dev v-net-0 up
```

Disable firewall to enable port forwarding

```sh
sudo systemctl stop firewalld
sudo iptables -t nat -A POSTROUTING -s 192.168.20.0/24 -o $EXTERNAL_IF -j MASQUERADE
sudo iptables -A FORWARD -i v-net-0 -o $EXTERNAL_IF -j ACCEPT
sudo iptables -A FORWARD -i $EXTERNAL_IF -o v-net-0 -m state --state RELATED,ESTABLISHED -j ACCEPT
sudo systemctl start firewalld
```

Remove all resources created in this lab:

```sh
sudo ip netns del red
sudo ip netns del blue
sudo ip link del veth-red-br 
sudo ip link del veth-blue-br 
sudo ip link set dev v-net-0 down
sudo brctl delbr v-net-0
```
