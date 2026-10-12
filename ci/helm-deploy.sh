#!/usr/bin/env bash
set -e
echo 'Deploying Helm charts...'
helm repo add company https://charts.company.com || true
helm repo update
helm upgrade --install quantum-optimizer company/quantum-optimizer --set image.tag=1.0
helm upgrade --install starlight-corridor company/starlight-corridor --set image.tag=1.0
helm upgrade --install global-refi company/global-refi --set image.tag=1.0
echo 'Helm deployment completed successfully.'
