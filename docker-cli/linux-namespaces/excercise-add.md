# Network Namespaces in Linux: Hands-on Lab

## Introduction

After mastering basic connectivity in Exercise 1 and bridge networking in Exercise 2, these additional exercises explore more advanced network namespace capabilities that mirror real-world container deployments. Container environments rarely exist in isolation—they typically need access to external resources and must expose services to other systems. Exercise 3 demonstrates how to provide internet access to namespaces using Network Address Translation (NAT), the same mechanism Docker uses to allow containers to reach external networks while maintaining isolation. Exercise 4 showcases how network namespaces combine with process isolation to create truly separated application environments, allowing you to run services in one namespace and access them from another—demonstrating the foundational concept behind containerized microservices. These exercises highlight how Linux namespaces provide the building blocks for sophisticated container networking scenarios.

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
