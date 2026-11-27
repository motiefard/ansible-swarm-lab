# Ansible Docker Swarm Lab

A practical infrastructure automation project using **Vagrant, KVM/QEMU, libvirt, Ansible, Docker Swarm, and a private Docker Registry**.

The project demonstrates how to provision and configure a multi-node Docker Swarm cluster, build container images, store them in a private registry, and deploy a Python Flask application with Nginx and Redis.

All infrastructure configuration and application deployment are automated using Ansible.

---

## 1. Project Objectives

The main objectives are:

- Practice Docker Swarm in a multi-node environment.
- Automate infrastructure configuration using Ansible.
- Install and configure Docker Engine on multiple Ubuntu VMs.
- Create a private Docker Registry shared by all Swarm nodes.
- Initialize and manage a Docker Swarm cluster.
- Build custom Docker images for Flask and Nginx.
- Deploy a multi-service application using Docker Stack.
- Practice service scaling, load balancing, self-healing, and rolling updates.
- Understand Ansible roles, variables, templates, loops, delegation, and idempotency.

---

## 2. Technologies

| Technology | Purpose |
|---|---|
| Ubuntu 24.04 | Host operating system |
| Vagrant 2.4.9 | VM management |
| KVM/QEMU | Virtualization |
| libvirt | VM and network management |
| Ubuntu 22.04 | Guest operating system |
| Ansible | Infrastructure automation |
| Docker Engine | Container runtime |
| Docker Swarm | Container orchestration |
| Docker Registry | Private image storage |
| Python Flask | Backend application |
| Nginx | Frontend and reverse proxy |
| Redis | Application cache and counter |
| YAML | Ansible and Docker Stack configuration |

### Host Environment

```text
Host OS: Ubuntu 24.04
Vagrant: 2.4.9
Virtualization: KVM/QEMU
Provider: libvirt
Vagrant plugin: vagrant-libvirt 0.12.2
Guest OS: Ubuntu 22.04
```

---

## 3. Infrastructure Architecture

The project uses three Ubuntu virtual machines.

| VM | IP Address | Role |
|---|---|---|
| swarm-manager | 192.168.56.10 | Swarm Manager + Registry |
| swarm-worker1 | 192.168.56.11 | Swarm Worker |
| swarm-worker2 | 192.168.56.12 | Swarm Worker |

All three VMs run Docker Engine.

### Infrastructure Diagram

```text
                 Ubuntu 24.04 Host
                        |
                        |
                 Vagrant + libvirt
                        |
             -------------------------
             |           |           |
             v           v           v
        Manager       Worker1     Worker2
      192.168.56.10  .56.11      .56.12
             |           |           |
             |           |           |
             +-----------+-----------+
                         |
                   Docker Swarm
                         |
                  Overlay Network
```

### Network Requirements

Docker Swarm uses the following ports:

| Port | Protocol | Purpose |
|---|---|---|
| 2377 | TCP | Swarm management |
| 7946 | TCP/UDP | Node communication |
| 4789 | UDP | Overlay network data path |
| 5000 | TCP | Private Docker Registry |
| 8080 | TCP | Application frontend |

---

## 4. Application Architecture

The application consists of three Docker Swarm services.

```text
                    Client
                      |
                      |
                Port 8080
                      |
                      v
              Nginx Frontend
                2 Replicas
                      |
                      |
                 /api requests
                      |
                      v
               Flask Backend
                2 Replicas
                      |
                      |
                      v
                  Redis
                 1 Replica
```

### Services

| Service | Image | Replicas | Purpose |
|---|---|---:|---|
| Nginx | nginx-frontend:1.0 | 2 | Frontend and reverse proxy |
| Flask | flask-app:1.0 | 2 | Backend REST API |
| Redis | redis:7-alpine | 1 | Request counter storage |

### Application Endpoints

| Endpoint | Description |
|---|---|
| `/` | Nginx frontend |
| `/api` | Flask API with Redis counter |
| `/health` | Flask health endpoint |

Application URL:

```text
http://192.168.56.10:8080/
```

API URL:

```text
http://192.168.56.10:8080/api
```

Health URL:

```text
http://192.168.56.10:8080/health
```

---

## 5. Private Docker Registry

A private Docker Registry runs on the manager VM.

Registry address:

```text
192.168.56.10:5000
```

The registry stores application images so that all Swarm nodes can retrieve them.

### Registry Architecture

```text
                  swarm-manager
                 192.168.56.10
                        |
                  Docker Registry
                     Port 5000
                        |
            -------------------------
            |           |           |
            v           v           v
         Manager     Worker1     Worker2
            |           |           |
            +-----------+-----------+
                  Pull Images
```

### Image Repository

```text
192.168.56.10:5000/
    |
    |-- nginx-frontend:1.0
    |
    |-- flask-app:1.0
    |
    |-- redis:7-alpine
```

Check registry repositories:

```bash
curl http://192.168.56.10:5000/v2/_catalog
```

Check image tags:

```bash
curl http://192.168.56.10:5000/v2/flask-app/tags/list
```

**Note:** This lab uses an HTTP registry. Docker must be configured to trust the registry as an insecure registry on every node.

---

## 6. Project Directory Structure

```text
ansible-swarm-lab/
│
├── Vagrantfile
├── ansible.cfg
├── README.md
│
├── inventory/
│   ├── hosts.ini
│   └── group_vars/
│       └── all.yml
│
├── playbooks/
│   ├── test-connectivity.yml
│   ├── install-docker.yml
│   ├── deploy-registry.yml
│   ├── init-swarm.yml
│   └── deploy-app.yml
│
├── roles/
│   │
│   ├── docker/
│   │   ├── tasks/
│   │   │   └── main.yml
│   │   └── handlers/
│   │       └── main.yml
│   │
│   ├── registry/
│   │   ├── defaults/
│   │   └── tasks/
│   │       └── main.yml
│   │
│   ├── swarm/
│   │   └── tasks/
│   │       ├── main.yml
│   │       └── join-workers.yml
│   │
│   └── app/
│       ├── tasks/
│       │   └── main.yml
│       └── templates/
│           └── stack.yml.j2
│
├── app/
│   │
│   ├── backend/
│   │   ├── app.py
│   │   ├── requirements.txt
│   │   └── Dockerfile
│   │
│   └── frontend/
│       ├── nginx.conf
│       └── Dockerfile
│
└── scripts/
```

### Directory Responsibilities

| Directory | Responsibility |
|---|---|
| `inventory/` | VM inventory and shared variables |
| `playbooks/` | Main Ansible execution entry points |
| `roles/docker/` | Docker installation and configuration |
| `roles/registry/` | Private registry deployment |
| `roles/swarm/` | Swarm initialization and worker joining |
| `roles/app/` | Application image building and deployment |
| `app/backend/` | Flask application |
| `app/frontend/` | Nginx configuration |
| `scripts/` | Supporting shell scripts |

---

## 7. Configuration

### Ansible Inventory

File:

```text
inventory/hosts.ini
```

Example:

```ini
[manager]
swarm-manager ansible_host=192.168.56.10

[workers]
swarm-worker1 ansible_host=192.168.56.11
swarm-worker2 ansible_host=192.168.56.12

[swarm:children]
manager
workers

[all:vars]
ansible_user=vagrant
ansible_ssh_private_key_file=.vagrant/machines/swarm-manager/libvirt/private_key
ansible_python_interpreter=/usr/bin/python3
```

Adjust SSH configuration according to your actual Vagrant environment.

### Shared Variables

File:

```text
inventory/group_vars/all.yml
```

Important application variables:

```yaml
# Docker Registry
registry_address: "192.168.56.10:5000"

# Docker Swarm
swarm_manager_ip: "192.168.56.10"
swarm_advertise_addr: "{{ swarm_manager_ip }}"
swarm_listen_addr: "0.0.0.0:2377"

# Application
app_stack_name: flask-app
app_deploy_directory: /opt/flask-app

# Image version
app_image_tag: "1.0"

flask_image: "{{ registry_address }}/flask-app:{{ app_image_tag }}"
nginx_image: "{{ registry_address }}/nginx-frontend:{{ app_image_tag }}"
redis_image: "{{ registry_address }}/redis:7-alpine"

# Replicas
flask_replicas: 2
nginx_replicas: 2
redis_replicas: 1
```

The file may also contain Ubuntu mirror, DNS, and Docker repository configuration variables.

**Design principle:** Shared configuration belongs in `inventory/group_vars/all.yml`. Avoid defining the same variables again in role defaults unless they are genuine role-specific fallback values.

---

# 8. Implementation Phases

The project was implemented in the following phases.

## Phase 1 — Infrastructure Preparation

Prepare the host environment:

- Install Vagrant.
- Configure KVM/QEMU.
- Configure libvirt.
- Install the `vagrant-libvirt` plugin.
- Download Ubuntu 22.04 Vagrant box.

Verify:

```bash
vagrant --version
vagrant plugin list
vagrant box list
```

## Phase 2 — Provision Virtual Machines

Create three Ubuntu VMs using Vagrant.

```bash
vagrant up
```

Verify:

```bash
vagrant status
```

Check VM connectivity:

```bash
vagrant ssh swarm-manager
```

## Phase 3 — Ansible Configuration

Configure Ansible to manage all three VMs.

Test connectivity:

```bash
ansible all -m ping
```

Expected:

```text
swarm-manager | SUCCESS
swarm-worker1 | SUCCESS
swarm-worker2 | SUCCESS
```

Important concepts:

- Inventory.
- Host groups.
- SSH authentication.
- Ansible configuration.
- Group variables.

## Phase 4 — Docker Installation

Install Docker Engine on all three VMs.

Execution:

```bash
ansible-playbook playbooks/install-docker.yml
```

Verify:

```bash
ansible swarm -b -m command -a "docker --version"
```

Important concepts:

- Ansible roles.
- APT repositories.
- GPG keys.
- Docker Engine.
- Docker services.
- Handlers.

## Phase 5 — Private Docker Registry

Deploy a private registry on the manager.

Execution:

```bash
ansible-playbook playbooks/deploy-registry.yml
```

Verify:

```bash
curl http://192.168.56.10:5000/v2/_catalog
```

Important concepts:

- Private Docker Registry.
- Image tagging.
- Image push and pull.
- Registry access from multiple VMs.

## Phase 6 — Initialize Docker Swarm

Initialize the manager and join workers.

Execution:

```bash
ansible-playbook playbooks/init-swarm.yml
```

Verify:

```bash
ansible manager -b -m command -a "docker node ls"
```

Expected:

```text
HOSTNAME        STATUS    AVAILABILITY   MANAGER STATUS
swarm-manager   Ready     Active         Leader
swarm-worker1   Ready     Active
swarm-worker2   Ready     Active
```

Important concepts:

- Swarm initialization.
- Manager and worker roles.
- Worker join tokens.
- Overlay networking.
- Ansible delegation.
- Conditional execution.
- Task inclusion.
- Idempotency.

## Phase 7 — Build and Deploy Flask Application

Build the Flask and Nginx images.

Push the images to the private registry.

Deploy the application using Docker Stack.

Execution:

```bash
ansible-playbook playbooks/deploy-app.yml
```

Verify:

```bash
ansible manager -b -m command -a \
  "docker stack services flask-app"
```

Expected:

```text
NAME              MODE         REPLICAS
flask-app_nginx   replicated   2/2
flask-app_flask   replicated   2/2
flask-app_redis   replicated   1/1
```

Test:

```bash
curl http://192.168.56.10:8080/
curl http://192.168.56.10:8080/api
curl http://192.168.56.10:8080/health
```

Important concepts:

- Dockerfile.
- Docker image building.
- Private registry.
- Docker Stack.
- Overlay network.
- Service discovery.
- Service replicas.
- Nginx reverse proxy.
- Flask API.
- Redis.

## Phase 8 — Test and Manage Docker Swarm

Practice operational management.

### Scale Flask

```bash
docker service scale flask-app_flask=4
```

Restore:

```bash
docker service scale flask-app_flask=2
```

### Scale Nginx

```bash
docker service scale flask-app_nginx=3
```

Restore:

```bash
docker service scale flask-app_nginx=2
```

### Test Automatic Recovery

Inspect tasks:

```bash
docker service ps flask-app_flask
```

Stop a running Flask container on its host:

```bash
docker rm -f CONTAINER_ID
```

Observe Swarm creating a replacement.

### Rolling Update

Change the Flask application version and update:

```yaml
app_image_tag: "1.1"
```

Deploy:

```bash
ansible-playbook playbooks/deploy-app.yml
```

### Rollback

```bash
docker service rollback flask-app_flask
```

### Monitoring

```bash
docker service ls
docker service ps flask-app_flask
docker service logs -f flask-app_flask
docker stats
```

Important concepts:

- Desired-state reconciliation.
- Service scaling.
- Routing mesh.
- Load balancing.
- Self-healing.
- Rolling updates.
- Rollbacks.
- Service monitoring.

---

# 9. Useful Commands

## Vagrant

```bash
vagrant status
vagrant up
vagrant halt
vagrant reload
vagrant ssh swarm-manager
vagrant destroy
```

## Ansible

```bash
# Test connectivity
ansible all -m ping

# Display inventory
ansible-inventory --graph

# Display host variables
ansible-inventory --host swarm-manager

# Check playbook syntax
ansible-playbook playbooks/deploy-app.yml --syntax-check

# Execute playbook
ansible-playbook playbooks/deploy-app.yml -v

# Execute with detailed output
ansible-playbook playbooks/deploy-app.yml -vv
```

## Docker

```bash
# Docker version
docker --version

# List containers
docker ps

# List images
docker images

# List networks
docker network ls

# List volumes
docker volume ls
```

## Docker Swarm

```bash
# Cluster nodes
docker node ls

# Services
docker service ls

# Service tasks
docker service ps flask-app_flask

# Service logs
docker service logs flask-app_flask

# Scale service
docker service scale flask-app_flask=4

# Inspect service
docker service inspect flask-app_flask --pretty

# Stack services
docker stack services flask-app

# Stack tasks
docker stack ps flask-app
```

---

# 10. Troubleshooting

### Check Swarm status

```bash
docker info --format '{{.Swarm.LocalNodeState}}'
```

### Check manager status

```bash
docker info --format '{{.Swarm.ControlAvailable}}'
```

### Check node availability

```bash
docker node ls
```

### Check registry

```bash
curl http://192.168.56.10:5000/v2/_catalog
```

### Check application services

```bash
docker stack services flask-app
```

### Check service errors

```bash
docker service ps flask-app_flask --no-trunc
```

### Check logs

```bash
docker service logs flask-app_flask
docker service logs flask-app_nginx
docker service logs flask-app_redis
```

### Common Problems

| Problem | Possible cause |
|---|---|
| Worker cannot join Swarm | Incorrect manager IP, token, or blocked port |
| Image pull failure | Registry connectivity or insecure registry configuration |
| Flask cannot connect to Redis | Incorrect service hostname or overlay network |
| Nginx returns 502 | Flask service unavailable |
| Replicas remain below desired count | Insufficient resources or image pull failure |
| Redis counter resets | Redis data not persisted or wrong volume placement |

---

# 11. Important Architectural Considerations

This project is a learning environment, not a production-ready deployment.

Some limitations should be addressed in future improvements.

### Redis Persistence

The current Redis service uses a Docker local named volume.

Local volumes are node-specific. If Redis is rescheduled to another VM, the new instance might not have the previous data.

Possible improvements:

- Placement constraints.
- Dedicated persistent storage.
- Redis backups.
- Redis replication.

### Registry Security

The private registry currently uses HTTP.

For production, configure HTTPS, authentication, and appropriate access controls.

### Application Health Checks

The Flask application has a `/health` endpoint, but the current Swarm stack does not yet configure a Docker health check.

This can be added in a future improvement.

### Ansible Idempotency

Some Docker build, push, and deployment commands currently execute every time the playbook runs.

A future improvement should avoid rebuilding unchanged images and should report accurate changes.

---

# 12. Learning Outcomes

After completing this project, you should understand:

| Area | Concepts |
|---|---|
| Virtualization | KVM, QEMU, libvirt, Vagrant |
| Automation | Ansible inventory, playbooks, roles |
| Configuration | Variables, templates, handlers |
| Advanced Ansible | Loops, delegation, conditionals, registered variables |
| Containerization | Dockerfiles, images, containers |
| Image management | Private Docker Registry |
| Orchestration | Docker Swarm |
| Networking | Overlay networks, routing mesh, service discovery |
| Application deployment | Flask, Nginx, Redis |
| Operations | Scaling, recovery, updates, rollback |
| Monitoring | Docker logs, service status, container statistics |

---

# 13. Future Improvements

Possible next development phases:

- Improve Ansible idempotency.
- Separate image building from application deployment.
- Add Docker health checks.
- Implement Redis persistent storage and backups.
- Add deployment and teardown playbooks.
- Add application configuration through Ansible variables.
- Introduce Docker secrets.
- Add monitoring with Prometheus and Grafana.
- Implement centralized logging.
- Add HTTPS to Nginx.
- Introduce CI/CD for automatic image building and deployment.

---

# 14. Project Summary

The final environment consists of:

```text
Ubuntu 24.04 Host
    |
    +-- Vagrant
    |
    +-- KVM/QEMU + libvirt
           |
           +-- swarm-manager
           |      |
           |      +-- Docker Swarm Manager
           |      +-- Private Docker Registry
           |      +-- Application Services
           |
           +-- swarm-worker1
           |      |
           |      +-- Docker Swarm Worker
           |      +-- Application Containers
           |
           +-- swarm-worker2
                  |
                  +-- Docker Swarm Worker
                  +-- Application Containers
```

Application services:

```text
Nginx:  2 replicas
Flask:  2 replicas
Redis:  1 replica
```

Registry:

```text
192.168.56.10:5000
```

Application:

```text
http://192.168.56.10:8080/
```

**Main goal:** Build, configure, deploy, and manage a multi-node Docker Swarm environment entirely through Ansible automation.
