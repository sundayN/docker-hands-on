# Network Namespaces in Linux: Hands-on Lab

## Introduction

Network namespaces are a key feature in Linux that provides network isolation by creating separate instances of the network stack. Each namespace has its own network interfaces, routing tables, firewall rules, and socket listings. This isolation is a core building block for container technologies like Docker and Kubernetes, allowing containers to have their own isolated network environments while running on the same host.

* [Exercise 1](excercise-1.md): Creating Basic Network Namespace Connectivity
* [Exercise 2](excercise-2.md): Creating a Bridge Network
* [Additional Exercises](excercise-add.md)
    * Exercise 3: Enable Internet Access for Namespaces
    * Exercise 4: Using Network Namespaces for Process Isolation


