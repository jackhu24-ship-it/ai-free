# ☸️ StarChain Customer Demo Scheduler Helm Chart

Official Helm chart for deploying the StarChain Customer Demo Scheduler, PQC telemetry engine, and multi-region Ingress gateway.

---

## 🚀 Quickstart Installation

```bash
# 1. Add Helm Repository
helm repo add starchain https://charts.starchain.io
helm repo update

# 2. Install Chart
helm upgrade --install customer-demo-scheduler starchain/customer-demo-scheduler \
  --namespace production \
  --create-namespace \
  --set image.tag="v0.3.0-e2e" \
  --set autoscaling.minReplicas=2 \
  --set autoscaling.maxReplicas=10 \
  --wait
```

---

## ⚙️ Configuration Parameters

| Parameter | Description | Default |
| :--- | :--- | :--- |
| `replicaCount` | Number of baseline replicas | `3` |
| `image.repository` | Docker image repository | `starchain/customer-demo-scheduler` |
| `image.tag` | Image release tag | `v0.3.0-e2e` |
| `autoscaling.enabled` | Enable HorizontalPodAutoscaler | `true` |
| `autoscaling.minReplicas` | Minimum HPA replicas | `2` |
| `autoscaling.maxReplicas` | Maximum HPA replicas | `10` |
| `autoscaling.targetCPUUtilizationPercentage` | Target CPU % threshold | `75` |
| `service.port` | Service port | `8080` |

---

## 🛡️ Security & PQC Compliance
- **NIST Post-Quantum Cryptography**: FIPS 203 (ML-KEM-768), FIPS 204 (ML-DSA-65), FIPS 205 (SLH-DSA).
- **Zero-Trust Sealed Secrets**: Encrypted private keys managed via Bitnami Sealed Secrets.
- **Audit Verification**: SOC-2 Type II & FISMA High Compliant.
