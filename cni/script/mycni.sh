#!/bin/bash
# Save as mycni.sh

# Read container network namespace path from stdin
read -d '' STDIN

# Extract the CNI_NETNS variable
CNI_NETNS=$(echo "$STDIN" | grep -o '"CNI_NETNS":"[^"]*' | cut -d '"' -f 4)
CNI_CONTAINERID=$(echo "$STDIN" | grep -o '"CNI_CONTAINERID":"[^"]*' | cut -d '"' -f 4)

# 1. Create Bridge (if it doesn't exist)
ip link show mycni-bridge > /dev/null 2>&1 || {
  ip link add name mycni-bridge type bridge
  ip link set mycni-bridge up
  ip addr add 10.22.0.1/24 dev mycni-bridge
}

# 2. Create veth pair
CONTAINER_IFNAME="eth0"
HOST_IFNAME="veth-${CNI_CONTAINERID:0:8}"
ip link add $HOST_IFNAME type veth peer name $CONTAINER_IFNAME

# 3. Add host-side veth to the bridge
ip link set dev $HOST_IFNAME master mycni-bridge
ip link set $HOST_IFNAME up

# 4. Place container-side veth into the namespace
ip link set $CONTAINER_IFNAME netns $CNI_NETNS

# 5. Configure container interface
ip netns exec $CNI_NETNS ip link set $CONTAINER_IFNAME name eth0
ip netns exec $CNI_NETNS ip addr add 10.22.0.2/24 dev eth0
ip netns exec $CNI_NETNS ip link set eth0 up
ip netns exec $CNI_NETNS ip route add default via 10.22.0.1

# 6. Output CNI result
echo '{
  "cniVersion": "0.3.1",
  "interfaces": [
    {
      "name": "eth0",
      "mac": "'"$(ip netns exec $CNI_NETNS ip link show eth0 | grep -o 'link/ether [^ ]*' | cut -d ' ' -f 2)"'",
      "sandbox": "'"$CNI_NETNS"'"
    }
  ],
  "ips": [
    {
      "version": "4",
      "address": "10.22.0.2/24",
      "gateway": "10.22.0.1"
    }
  ]
}'