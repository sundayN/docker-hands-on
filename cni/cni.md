# Container Network Interface (CNI)

## Introduction

Container Network Interface (CNI) is a specification and set of libraries for configuring network interfaces in Linux containers. The exercises on Linux network namespaces and Docker networking that you've completed provide the fundamental building blocks that CNI plugins automate and standardize. CNI creates a common interface for different container runtimes (Docker, containerd, CRI-O) to connect with various networking solutions.

## The CNI Process

When a container runtime needs to set up networking for a new container, it follows these steps:

1. **Create Network Namespace** - Isolate the container's network stack
2. **Create Bridge Network** - Set up a virtual switch for container communication
3. **Create veth pairs** - Create virtual Ethernet interfaces
4. **Attach veth to Namespace** - Connect one end to the container
5. **Attach other veth to bridge** - Connect the other end to the virtual switch
6. **Assign IP address** - Configure network addressing
7. **Bring the interfaces up** - Activate the network connections

These are exactly the steps you manually performed in the Linux namespaces exercises and that Docker automates for you!

## CNI Implementations

Different CNI plugins implement these steps with various features and optimizations:

## Comparison Between CNI Implementations

| CNI Plugin | Network Type | Performance | Security Features | Use Case |
|------------|--------------|-------------|-------------------|----------|
| Flannel    | Overlay      | Good        | Basic             | Simple K8s clusters (default for k3s)|
| Calico     | Layer 3      | Excellent   | Advanced policies | Production environments |
| Weave Net  | Overlay      | Good        | Encryption        | Multi-cloud deployments |
| Cilium     | eBPF-based   | Excellent   | Layer 7 policies  | Security-focused environments |
| OVN-Kubernetes | Overlay  | Good to Excellent | Advanced policies | OpenShift clusters (default) |
| AWS VPC    | Native VPC   | Excellent   | AWS IAM           | AWS EKS clusters |

## Connection to Previous Exercises

In the Linux namespaces exercise, you manually performed the CNI steps:

- Creating namespaces (`ip netns add red`)
- Creating veth pairs (`ip link add veth-red type veth peer name veth-red-br`)
- Setting up a bridge (`brctl addbr v-net-0`)
- Connecting interfaces (`ip link set veth-red netns red`)
- Configuring IP addresses (`ip -n red addr add 192.168.20.2/24 dev veth-red`)

In the Docker networking exercise, you observed how Docker automatically:

- Creates network namespaces for containers
- Sets up the `docker0` bridge
- Manages IP allocation
- Configures veth pairs between containers and the bridge

CNI standardizes these operations across container runtimes:

1. When Kubernetes creates a pod, it delegates network setup to the CNI
2. The CNI plugin implements the necessary namespace, interface, and routing configurations
3. Different CNI plugins offer different features (overlay vs. direct routing, performance optimizations, security policies)

## The Relationship Between CNI and Container Runtimes

CNI (Container Network Interface) is not a container runtime itself, but a standard interface that container runtimes use to configure networking for containers and pods. When a container or pod is created, the container runtime delegates the network setup to a CNI plugin, which performs tasks such as creating network namespaces, veth pairs, bridges, and assigning IP addresses.

The container runtime is responsible for managing the container lifecycle (create, start, stop, delete), while the CNI plugin is responsible for setting up and tearing down the network connectivity for those containers.

### How the Integration Works

1. **Container runtime** creates a new container or pod.
2. The runtime calls the **CNI plugin** (with a standardized JSON configuration) to set up networking.
3. The **CNI plugin** configures the network namespace, interfaces, and routes.
4. The runtime starts the container with the configured network.

### Common Container Runtimes and CNI Support

| Runtime      | Description                                      | CNI Support | Notes                                                                 |
|--------------|--------------------------------------------------|-------------|-----------------------------------------------------------------------|
| containerd   | Lightweight, industry-standard runtime           | Yes         | Used by Kubernetes, Docker, and others                                |
| CRI-O        | Kubernetes-focused runtime for OpenShift, K8s    | Yes         | Designed to work with Kubernetes CRI and CNI                          |
| Docker (dockerd) | Popular container engine (legacy)            | Partial     | Uses its own networking by default, but can be configured for CNI     |
| Podman       | Daemonless, rootless container engine            | Yes         | Uses CNI plugins for networking by default                            |
| rkt (Rocket) | App container runtime (now deprecated)           | Yes         | Early adopter of CNI                                                  |
| Kata Containers | Lightweight VMs for container workloads       | Yes         | Uses CNI for networking                                               |
| gVisor       | User-space kernel for containers                 | Yes         | Integrates with CNI for networking                                    |

> **Note:**
>
> - **Podman** is a container engine/manager, not a low-level runtime like `runc`, but it is often referred to as a runtime in the context of container orchestration. Podman uses CNI plugins for networking.
> - **Docker (dockerd)** traditionally uses its own networking stack, but with Kubernetes (via dockershim) or special configuration, it can use CNI.

## Kubernetes, CNI and Container Runtimes

When a pod is created in Kubernetes, the following sequence occurs to set up networking:

1. **Kubernetes (kubelet)** instructs the container runtime to create a pod.
2. The **container runtime** (e.g., containerd, CRI-O, Docker, Podman) creates the pod’s containers and their network namespaces.
3. The runtime calls the **CNI plugin** to configure networking for the pod.
4. The **CNI plugin** sets up the network (veth pairs, bridge, IP assignment, routes, etc.) according to the cluster’s CNI configuration.
5. The pod is now connected to the cluster network and can communicate with other pods and services.

### Visual Overview

```mermaid
flowchart TD
    subgraph Kubernetes Node
        Kubelet[Kubelet]
        Runtime[Container Runtime <br/> containerd, CRI-O, Podman]
        CNI[CNI Plugin <br/> Calico, Flannel, etc]
        Net[Linux Networking <br/> namespaces, veth, bridge]
    end

    Kubelet -->|1.Create Pod| Runtime
    Runtime -->|2.Request Network Setup| CNI
    CNI -->|3.Configure| Net
    Net -->|4.Network Ready| Runtime
    Runtime -->|5.Pod Running| Kubelet
```

**Legend:**

- **Kubelet:** Node agent that manages pods and containers
- **Container Runtime:** Manages container lifecycle (e.g., containerd, CRI-O, Podman)
- **CNI Plugin:** Implements network setup/teardown
- **Linux Networking:** Kernel features (namespaces, veth, bridges, routes)

### Example Flow

- User creates a Pod via `kubectl`.
- Kubelet receives the request and asks the container runtime to start the Pod.
- The runtime creates the container and asks the CNI plugin to set up networking.
- The CNI plugin configures the pod’s network namespace, attaches it to the cluster network, and assigns an IP.
- The pod is now networked and ready for use.
