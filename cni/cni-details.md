
# CNI in detail
### 1. Flannel

Flannel provides a simple overlay network that gives each host and container a subnet.

**Key Features:**

- Layer 3 IPv4 network between nodes
- Uses the Kubernetes host network for encapsulation
- Multiple backend types: VXLAN, host-gw, UDP
- Simple configuration with minimal parameters

**Example Configuration:**

```json
{
  "name": "mynet",
  "type": "flannel",
  "delegate": {
    "isDefaultGateway": true
  }
}
```

### 2. Calico

Calico is a networking and security solution that provides a pure Layer 3 approach without overlays for maximum performance.

**Key Features:**

- Layer 3 networking with BGP
- Network policy enforcement
- No overlay, direct routing between hosts
- Excellent performance and scalability
- Integrated network security policies

**Example Configuration:**

```json
{
  "name": "calico-network",
  "type": "calico",
  "ipam": {
    "type": "calico-ipam"
  }
}
```

### 3. Weave Net

Weave creates a virtual network that connects containers across multiple hosts.

**Key Features:**

- Encryption for secure communication
- Automatic IP allocation and discovery
- Works without external cluster store
- Multicast routing support
- Easy setup with minimal configuration

**Example Configuration:**

```json
{
  "name": "weave-net",
  "type": "weave-net"
}
```

### 4. Cilium

Cilium uses eBPF for highly efficient networking, security, and observability.

**Key Features:**

- BPF-based networking
- Layer 3-7 security policies
- Advanced load balancing capabilities
- API-aware network security
- Enhanced observability

**Example Configuration:**

```json
{
  "name": "cilium",
  "type": "cilium-cni"
}
```

### 5. AWS VPC CNI

This CNI plugin allows Kubernetes pods to have the same IP address inside the pod as they do on the VPC network.

**Key Features:**

- Native VPC networking
- Pods receive VPC IPs directly
- Leverages ENI (Elastic Network Interfaces)
- High performance with AWS infrastructure

**Example Configuration:**

```json
{
  "name": "aws-cni",
  "type": "aws-cni",
  "vpcSubnet": "subnet-12345678"
}
```

## Hands-on Exercise: Implementing a Basic CNI Plugin (Optional)

Let's create a simplified CNI plugin that implements the steps you've learned in a [script](./script/mycni.sh):

### Step 1: Make the script executable

```bash
chmod +x mycni.sh
```

### Step 2: Create a CNI configuration file

```json
{
  "cniVersion": "0.3.1",
  "name": "mycni-network",
  "type": "mycni.sh"
}
```



## Advanced CNI Concepts

### Multi-Network Support

CNI allows containers to connect to multiple networks simultaneously:

```json
[
  {
    "name": "primary-network",
    "type": "calico",
    "ipam": { "type": "calico-ipam" }
  },
  {
    "name": "service-network",
    "type": "macvlan",
    "master": "eth0"
  }
]
```

### Network Policies

Many CNI implementations support network policies for security:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-specific-traffic
spec:
  podSelector:
    matchLabels:
      app: web
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: api
    ports:
    - protocol: TCP
      port: 80
```

## Summary

The Container Network Interface (CNI) standardizes how container runtimes interact with networking solutions. By understanding the Linux network namespace operations and Docker's networking implementation, you now understand the fundamental building blocks that CNI plugins automate.

Different CNI implementations offer various features and optimizations for different use cases, from simple overlay networks to high-performance direct routing and advanced security features.

## Further Resources

- [CNI Specification](https://github.com/containernetworking/cni/blob/master/SPEC.md)
- [Kubernetes Networking](https://kubernetes.io/docs/concepts/cluster-administration/networking/)
- [CNI Plugins Repository](https://github.com/containernetworking/plugins)