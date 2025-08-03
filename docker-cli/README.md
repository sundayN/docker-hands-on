# Container Networking Deep Dive

This repository contains hands-on exercises to understand container networking fundamentals, starting from Linux network namespaces to Docker networking and Container Network Interface (CNI).

## Structure

### 1. Linux Network Namespaces

- Basic network isolation in Linux
- Creating and managing network namespaces
- Virtual ethernet (veth) pairs
- Network namespace communication
- Bridge networking basics

### 2. Docker Networking

- Understand Docker's default bridge network architecture
- Learn how to access and inspect container network namespaces
- Test container connectivity and understand network isolation
- Configure port publishing and understand Docker's NAT implementation
- Create custom networks and utilize DNS resolution between containers

## Learning Path

This tutorial demonstrates how Docker networking is built on top of Linux networking primitives, providing:

1. Understanding of network isolation
2. Container communication patterns
3. Bridge networking fundamentals
4. Foundation for understanding CNI

## Examples

1. Network Namespace Exercises:
    - Create isolated network namespaces
    - Connect namespaces using veth pairs
    - Configure IP addressing
    - Set up basic routing

2. Docker Networking Exercises:
    - Create custom bridge networks
    - Connect containers to multiple networks
    - Demonstrate container DNS resolution
    - Configure port publishing

## Prerequisites

- Linux environment
- Docker installed
- Basic networking knowledge
