# Exercise 4: Multi-stage Builds

## Introduction

Multi-stage builds are a powerful feature in Docker that allows you to use multiple FROM statements in your Dockerfile. Each FROM instruction can use a different base, and each begins a new stage of the build. This is especially useful for creating minimal production images for compiled languages.

## Objectives

- Understand the concept of multi-stage builds
- Create a multi-stage Dockerfile for a Go application
- Compare single-stage vs. multi-stage build image sizes
- Learn best practices for multi-stage builds

## Prerequisites

- Completed Exercise 3: Optimizing Images
- Docker installed on your system

## Instructions

### Step 1: Understanding Multi-stage Builds

In a multi-stage build:

1. The first stage builds/compiles the application
2. The second stage copies only the artifacts needed from the first stage
3. The final image contains only what's necessary to run the application

This produces much smaller images, especially for compiled languages like Go, Rust, or C++.

### Step 2: Create a Sample Go Application

Let's create a simple Go application to demonstrate multi-stage builds:

1. Create a new directory:

   ```bash
   mkdir -p ./go-app
   cd ./go-app
   ```

2. Create a `go.mod` file in the same directory:

   ```bash
   echo 'module go-app
   go 1.16' > go.mod
   ```

3. Create a simple Go web server (`main.go`):

   ```bash
   cat > main.go << 'EOF'
   package main

   import (
       "fmt"
       "log"
       "net/http"
   )

   func handler(w http.ResponseWriter, r *http.Request) {
       fmt.Fprintf(w, "Hello from Go! You've requested: %s\n", r.URL.Path)
   }

   func main() {
       http.HandleFunc("/", handler)
       fmt.Println("Server started on port 8080")
       log.Fatal(http.ListenAndServe(":8080", nil))
   }
   EOF
   ```

### Step 3: Create a Single-stage Dockerfile

First, let's create a single-stage Dockerfile for comparison:

```bash
cat > Dockerfile.single << 'EOF'
FROM golang:1.16

WORKDIR /app

COPY go.mod .

COPY main.go .

RUN go build -o server .

EXPOSE 8080

CMD ["./server"]
EOF
```

Build the single-stage image:

```bash
docker build -f Dockerfile.single -t go-app:single-stage .
```

### Step 4: Create a Multi-stage Dockerfile

Now, let's create a multi-stage Dockerfile:

```bash
cat > Dockerfile.multi << 'EOF'
# Stage 1: Build the application
FROM golang:1.16 AS builder

WORKDIR /app

COPY go.mod .

COPY main.go .

# Build the application with static linking
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o server .

# Stage 2: Create the minimal runtime image
FROM alpine:3.14

WORKDIR /app

# Copy only the binary from the build stage
COPY --from=builder /app/server .

EXPOSE 8080

CMD ["./server"]
EOF
```

Build the multi-stage image:

```bash
docker build -f Dockerfile.multi -t go-app:multi-stage .
```

### Step 5: Compare Image Sizes

Compare the sizes of the two images:

```bash
docker image ls go-app
```

You should see that the multi-stage build produces a much smaller image.

### Step 6: Using Distroless Base Images

For an even more minimal image, let's try using Google's distroless base image:

```bash
cat > Dockerfile.distroless << 'EOF'
# Stage 1: Build the application
FROM golang:1.16 AS builder

WORKDIR /app

COPY go.mod .

COPY main.go .

# Build the application with static linking
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o server .

# Stage 2: Use distroless as minimal runtime image
FROM gcr.io/distroless/static-debian11

WORKDIR /app

# Copy only the binary from the build stage
COPY --from=builder /app/server .

EXPOSE 8080

CMD ["/app/server"]
EOF
```

Build the distroless image:

```bash
docker build -f Dockerfile.distroless -t go-app:distroless .
```

Compare all three image sizes:

```bash
docker image ls go-app
```

### Step 7: Run the Different Images

Run containers from each image:

```bash
# Single-stage container
docker run -d -p 8081:8080 --name go-single go-app:single-stage

# Multi-stage container
docker run -d -p 8082:8080 --name go-multi go-app:multi-stage

# Distroless container
docker run -d -p 8083:8080 --name go-distroless go-app:distroless
```

Test each endpoint:

```bash
curl http://localhost:8081
curl http://localhost:8082
curl http://localhost:8083
```

### Step 8: Advanced Multi-stage Techniques

Here are some advanced techniques for multi-stage builds:

1. **Named stages**: You can name stages (as we did with `AS builder`) and reference them later.

2. **Multiple FROM statements**: You can have multiple FROM statements to use different base images for different parts of your build.

3. **Selective copying**: You can copy specific artifacts from one stage to another:

   ```dockerfile
   COPY --from=builder /app/build/libs/mylib.jar /app/
   ```

4. **Using external images**: You can copy from a completely separate image:

   ```dockerfile
   COPY --from=nginx:latest /etc/nginx/nginx.conf /nginx.conf
   ```

## Discussion

Consider these points:

- Why is image size important in a production environment?
- What are the security benefits of multi-stage builds?
- What types of applications benefit most from multi-stage builds?
- What are the trade-offs of using distroless images vs. alpine images?


## Discussion Answers

### Why is image size important in a production environment?

- Smaller images transfer faster, reducing deployment time
- Reduced storage requirements in registries and hosts
- Faster container startup times, improving scaling and recovery
- Smaller attack surface with fewer unnecessary components
- Lower resource consumption and bandwidth costs
- Improved CI/CD pipeline efficiency

### What are the security benefits of multi-stage builds?

- Build tools and dependencies are excluded from the final image
- Reduced attack surface with fewer installed packages
- Build-time secrets don't persist in the runtime image
- Follows the principle of least privilege
- Smaller images are easier and faster to scan for vulnerabilities

### What types of applications benefit most from multi-stage builds?

- Compiled languages (Go, Rust, C/C++, Java)
- Applications with complex build dependencies but simple runtime needs
- Frontend applications requiring build tools (npm, webpack)
- Applications with large development dependencies
- Any application where keeping the runtime environment minimal is important

### What are the trade-offs of using distroless images vs. alpine images?

- **Distroless advantages**: Extremely minimal, no shell/package manager, smallest attack surface
- **Distroless disadvantages**: Difficult to debug (no shell), can't install packages at runtime
- **Alpine advantages**: Small but includes basic utilities, has package manager for runtime installs
- **Alpine disadvantages**: Uses musl libc instead of glibc (potential compatibility issues)
- Alpine provides better debugging and troubleshooting capabilities
- Distroless offers superior security posture with fewer components

## Next Steps

In the next exercise, you will learn about working with arguments and environment variables in Dockerfiles.
