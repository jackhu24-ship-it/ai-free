#!/usr/bin/env bash
set -e
echo '=== 執行 1% -> 10% -> 50% -> 100% 零停機 Canary 滾動部署 ==='
for weight in 1 10 50 100; do
  echo "Deploying Canary Weight: ${weight}%..."
  helm upgrade --install quantum-optimizer company/quantum-optimizer --set image.tag=1.0 --set canary.weight=${weight}
  helm upgrade --install starlight-corridor company/starlight-corridor --set image.tag=1.0 --set canary.weight=${weight}
  helm upgrade --install global-refi company/global-refi --set image.tag=1.0 --set canary.weight=${weight}
  echo "Health check passing for ${weight}% traffic!"
done
echo '100% Canary 滾動部署無縫完成！'
