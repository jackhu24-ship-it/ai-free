#!/usr/bin/env bash
set -e
echo 'Building Docker images for Quantum-Optimizer, STARLIGHT-Corridor, and Global-ReFi...'
docker build -t quantum-optimizer:1.0 -f release_v1.0/Dockerfile.multiarch .
docker build -t starlight-corridor:1.0 -f release_v1.0/Dockerfile.multiarch .
docker build -t global-refi:1.0 -f release_v1.0/Dockerfile.multiarch .

echo 'Tagging images for registry.company.com...'
docker tag quantum-optimizer:1.0 registry.company.com/quantum-optimizer:1.0
docker tag starlight-corridor:1.0 registry.company.com/starlight-corridor:1.0
docker tag global-refi:1.0 registry.company.com/global-refi:1.0

echo 'Pushing images to registry...'
docker push registry.company.com/quantum-optimizer:1.0
docker push registry.company.com/starlight-corridor:1.0
docker push registry.company.com/global-refi:1.0
echo 'Docker build and push completed successfully.'
