"""
Extract and generate all 4 standard Mermaid .mmd diagram files for 01_Specs.
Synchronize to both local workspace and G Drive.
"""
import os
import shutil

LOCAL_SPECS = os.path.dirname(os.path.abspath(__file__))

mmd_diagrams = {
    "fig1_system_topology.mmd": """graph TD
    User["User Prompt / High-Frequency Telemetry Stream"] --> EdgeRouter{"PHANToM Hybrid Edge Router<br/>(Dispatch Latency <= 1.85us)"}
    
    %% Fast-Path Edge
    EdgeRouter -->|"VRAM < 85% & Latency Sensitive"| LocalEngine["Local Microkernel / Nano<br/>(0.00ms Network Egress)"]
    
    %% Elastic Cloud Fallback
    EdgeRouter -->|"VRAM >= 85% OR Complex Reasoning"| FirebaseGateway["Firebase Genkit AI Gateway<br/>(Cloud Functions / Gemini 1.5 Pro)"]
    
    LocalEngine --> StateSync["Deterministic Token State Sync<br/>(IEEE 802.1AS PTP)"]
    FirebaseGateway --> StateSync
    
    StateSync --> CustomsGuard{"ASIL-D Customs & ZDR Guard<br/>(50GB E-STOP / 2-Pass Overwrite)"}
    CustomsGuard --> Output["Verified Sovereign Response (0.00MB Residual)"]
""",

    "fig2_temporal_sequence.mmd": """sequenceDiagram
    autonumber
    participant Client as Web/Mobile Ingress Client
    participant Router as Hybrid Edge Router (Rust)
    participant Nano as On-Device Microkernel
    participant FB as Firebase Genkit Cloud Logic
    participant ZDR as 2-Pass ZDR Sanitizer
    
    Client->>Router: Send Query / Event Ingress (P99 <= 1.5ms)
    Router->>Router: Inspect VRAM Budget (< 85%) & Task Graph
    alt Fast-Path Local Execution
        Router->>Nano: In-Memory Zero-Copy Inference Dispatch
        Nano-->>Router: Sub-millisecond Candidate Output (0.30us)
    else Elastic Cloud Fallback
        Router->>FB: Invoke Firebase Genkit Extension via HTTPS
        FB-->>Router: Deep Causal Multi-Step Reasoning Stream
    end
    Router->>ZDR: Trigger 2-Pass Bitmask Overwrite (0xAA -> 0x00)
    ZDR-->>Client: Release Verified Sanitized Payload (0.00MB Residual)
""",

    "fig3_state_machine.mmd": """stateDiagram-v2
    [*] --> Standby: System Init & VRAM Calibration
    
    Standby --> Ingress: Sensor Event / User Prompt Arrives
    Ingress --> Evaluation: Inspect VRAM Pressure & Cognitive Load
    
    Evaluation --> FastPathEdge: VRAM < 85% AND Low Complexity
    Evaluation --> CloudFallback: VRAM >= 85% OR Deep Reasoning
    
    FastPathEdge --> ZDR_Sanitization: Local Token Output Generated (0.30us)
    CloudFallback --> ZDR_Sanitization: Firebase Cloud Stream Received
    
    ZDR_Sanitization --> Verification: 2-Pass Memory Cleansing (0xAA -> 0x00)
    Verification --> Release: Residual Verified == 0.00 MB
    
    Release --> Standby: Safe State Re-armed
""",

    "fig4_defense_matrix.mmd": """flowchart LR
    subgraph Ingress Threats
        T1["Memory Leak / Unbounded LLM Loop"]
        T2["Sensitive Customer Data Retention"]
        T3["Network Partition & Split-Brain Hallucination"]
    end

    subgraph ASIL-D Defense Hard Gates
        G1{"50GB Hardware VRAM E-STOP"}
        G2{"2-Pass ZDR Memory Sanitizer (0xAA -> 0x00)"}
        G3{"IEEE 802.1AS Deterministic Ring Rollback"}
    end

    subgraph Sovereign Guarantees
        R1["50ms Hard Safe-State Takeover"]
        R2["0.00 MB Physical Memory Residual PASS"]
        R3["Zero Split-Brain Synchronized SSOT"]
    end

    T1 --> G1 --> R1
    T2 --> G2 --> R2
    T3 --> G3 --> R3
"""
}

def export_mmd_files():
for base_dir in [LOCAL_SPECS]:
        os.makedirs(base_dir, exist_ok=True)
        for filename, content in mmd_diagrams.items():
            file_path = os.path.join(base_dir, filename)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"Exported MMD: {file_path}")

if __name__ == "__main__":
    export_mmd_files()
