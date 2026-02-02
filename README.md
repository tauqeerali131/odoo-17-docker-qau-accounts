# Dockerized Odoo 17 – QAU Accounts Module

This repository contains a fully containerized deployment of **Odoo 17** with a custom-developed accounting module (`qau_accounts`) created as part of a Master's thesis research project.

## Features
- Odoo 17 (official image)
- PostgreSQL database
- Custom accounting module (`qau_accounts`)
- Automatic database restoration from SQL backup
- One-command deployment

## Deployment

### Prerequisites
- Docker
- Docker Compose

### Steps
```bash
git clone https://github.com/YOUR_USERNAME/odoo-docker.git
cd odoo-docker
docker-compose up -d
