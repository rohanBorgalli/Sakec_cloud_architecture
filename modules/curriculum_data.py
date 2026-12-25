"""
PG-Level Curriculum Theory, Real-World Scenarios, and Mastery Challenges
for EP26205: Cloud Architecture & Electronic Systems (FY PG - M. Tech. Electronics)
"""

MODULES = {
    "M1": {
        "id": "M1",
        "short_title": "Module 1: Cloud-Native Foundations",
        "title": "Module 1: Foundations of Cloud Architecture for Electronic Systems",
        "badge_name": "Cloud-Native Architect",
        "co_focus": "CO1 & CO2 — Cloud-Native Design & Device-to-Cloud Communication",
        "overview": (
            "Modern embedded and cyber-physical electronic systems no longer operate in isolation. "
            "At the postgraduate level, architecting cloud-integrated electronics requires balancing "
            "service abstraction (IaaS/PaaS/SaaS), elastic compute scaling, multi-zone fault tolerance, "
            "and deterministic device-to-cloud protocols (MQTT, CoAP, HTTP/REST)."
        ),
        "theory_sections": [
            {
                "heading": "1.1 Cloud Computing Service Models (IaaS, PaaS, SaaS) for Electronic Workloads",
                "content": """
- **Infrastructure as a Service (IaaS):** Provides raw virtualized compute, block storage, and software-defined networking (e.g., AWS EC2, Azure VMs, GCP Compute Engine). Ideal when electronic systems require **custom kernel drivers, FPGA/GPU PCIe passthrough, or proprietary industrial protocols**.
- **Platform as a Service (PaaS):** Abstracts OS patching and runtime orchestration (e.g., AWS IoT Core, Azure IoT Hub, Google Cloud Run, Render). Best for **rapid telemetry ingestion, managed MQTT brokers, and event-driven serverless pipelines (FaaS)**.
- **Software as a Service (SaaS):** Turnkey cloud applications (e.g., ThingsBoard Cloud, Grafana Cloud, fleet analytics portals). Minimizes operational overhead but restricts low-level protocol tuning and data residency control.
- **PG Architectural Trade-off:** Higher abstraction lowers Mean Time to Deploy (MTTD) but increases vendor lock-in and reduces control over tail latency (p99).
"""
            },
            {
                "heading": "1.2 Electronic Systems in Cloud Ecosystems",
                "content": """
- **End-to-End Hardware-Cloud Dataflow:** Physical Transducer → Signal Conditioning & ADC → Embedded MCU/SoC (ESP32, STM32, ARM Cortex-A, FPGA) → Edge Gateway / WAN Backhaul → Cloud Ingestion Broker → Stream Processor → Time-Series Storage & Digital Control Loop.
- **Key Constraints:** Embedded hardware operates under strict **power budgets (mW–W), RAM ceilings (KB–MB), and intermittent wireless links**, whereas cloud services assume elastic power and virtually unbounded compute.
- **Device Shadow / Digital State Pattern:** Cloud platforms maintain a persistent JSON state shadow so mobile/web dashboards can query or command intermittently connected hardware asynchronously.
"""
            },
            {
                "heading": "1.3 Cloud-Native Principles: Scalability, Elasticity & Fault Tolerance",
                "content": """
- **Horizontal vs. Vertical Scaling:** Vertical scaling (scale-up) adds CPU/RAM to one node and hits physical ceilings; Horizontal scaling (scale-out) replicates stateless ingestion/processing containers behind a Load Balancer.
- **Elasticity:** Automated, policy-driven scaling (e.g., CPU > 70% or Kafka/MQTT queue depth > threshold) that expands during telemetry storms and shrinks during idle windows to preserve cost efficiency.
- **Fault Tolerance & High Availability (HA):** Eliminating Single Points of Failure (SPOF) via **Multi-AZ (Availability Zone) active-active clusters, circuit breakers, exponential backoff with jitter, and dead-letter queues (DLQs)** for corrupted telemetry frames.
"""
            },
            {
                "heading": "1.4 Device-to-Cloud Connectivity: MQTT, HTTP/REST & CoAP",
                "content": """
| Protocol | Transport | Architecture | Header Overhead | Best Electronic Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **MQTT** | TCP (TLS) | Publish / Subscribe | ~2 bytes (fixed) | Continuous telemetry, unreliable networks, QoS 0/1/2 guarantees |
| **CoAP** | UDP (DTLS) | Request / Response | ~4 bytes | Ultra-low-power battery/NB-IoT nodes, constrained RAM/ROM |
| **HTTP/REST** | TCP (TLS) | Request / Response | ~200–800 bytes | Firmware downloads, occasional bulk uploads, universal firewall traversal |

- **MQTT QoS Levels:** *QoS 0* (At most once — lowest latency, possible loss), *QoS 1* (At least once — PUBACK, requires idempotent cloud ingestion), *QoS 2* (Exactly once — 4-way handshake, highest latency/battery cost).
"""
            },
            {
                "heading": "1.5 Research Trends: Cloud Integration for IoT & Cyber-Physical Systems (CPS)",
                "content": """
- **Cloud-to-Thing Continuum:** Seamless workload migration across microcontrollers, 5G Multi-Access Edge Computing (MEC), regional fog clusters, and hyperscale clouds.
- **Deterministic CPS Networking:** Combining Time-Sensitive Networking (TSN) at the factory floor with bounded-latency cloud ingestion for closed-loop industrial automation.
- **Open Research Gaps:** Energy-proportional protocol adaptation, sub-10 ms closed-loop predictability over public WANs, and semantic interoperability across heterogeneous sensor vendors.
"""
            },
        ],
        "real_world_examples": [
            {
                "title": "Smart Grid Substation Telemetry Burst (Utility Scale)",
                "problem": "12,000 distribution transformers report voltage/harmonic phasors every 5 seconds. During a monsoon grid fault, event-driven alarms spike traffic by 14x within 3 seconds.",
                "architecture": "Managed PaaS MQTT Broker (QoS 1) with horizontal auto-scaling ingestion workers, dead-letter queue for malformed frames, and Multi-AZ failover.",
                "lesson": "Static IaaS VMs suffer 90-second cold boot delays and drop critical fault alarms; stateless auto-scaling PaaS + MQTT QoS 1 preserves zero-loss ingestion."
            },
            {
                "title": "Precision Agriculture Soil-Moisture Fleet (Battery Constrained)",
                "problem": "2,500 solar/coin-cell sensor nodes spread across 400 hectares communicate over lossy LoRaWAN/NB-IoT links with 12% packet loss.",
                "architecture": "CoAP over UDP with Confirmable (CON) messages and DTLS session resumption, aggregating at a local solar gateway before cloud sync.",
                "lesson": "TCP handshakes + HTTP headers drain batteries 5–8x faster than CoAP over UDP in lossy RF environments."
            }
        ],
        "scenario_challenge": {
            "title": "Decision Scenario: Autonomous Cold-Chain Vaccine Logistics",
            "prompt": (
                "You are architecting a cloud telemetry backend for 5,000 refrigerated vaccine trucks crossing cellular dead zones. "
                "Regulatory compliance mandates zero missing temperature excursion alerts, while cellular SIM data plans are strictly capped. "
                "Which architectural combination is most defensible for a PG design review?"
            ),
            "options": [
                "HTTP/1.1 POST every 5 seconds to a single large IaaS VM with vertical scaling",
                "MQTT (QoS 1) with local ring-buffer persistence on the MCU, persistent sessions, and Multi-AZ auto-scaling PaaS broker",
                "CoAP Non-Confirmable (NON) over UDP directly to a single-region SaaS dashboard",
                "MQTT (QoS 0) over unencrypted TCP to minimize cellular payload size"
            ],
            "correct_index": 1,
            "explanation": (
                "MQTT QoS 1 guarantees at-least-once delivery with tiny 2-byte headers, local MCU ring-buffering prevents data loss in cellular dead zones, "
                "and a Multi-AZ auto-scaling PaaS broker eliminates single points of failure during reconnection storms."
            )
        },
        "quiz": [
            {
                "q": "During a sudden 10x telemetry storm from an industrial sensor fleet, why does horizontal auto-scaling outperform vertical scaling?",
                "options": [
                    "Horizontal scaling distributes load across stateless replicas without reboot downtime or single-host hardware ceilings",
                    "Vertical scaling automatically switches TCP traffic to UDP without changing firmware",
                    "Horizontal scaling eliminates the need for transport-layer encryption",
                    "Vertical scaling cannot run Linux containers"
                ],
                "ans": 0,
                "exp": "Vertical scaling hits physical CPU/RAM limits and often requires instance restarts; horizontal scaling adds stateless replicas behind load balancers seamlessly."
            },
            {
                "q": "A battery-powered NB-IoT environmental node with 32 KB RAM experiences 10% wireless packet loss. Which protocol minimizes radio-on time and header overhead?",
                "options": [
                    "HTTP/1.1 with JSON payloads",
                    "CoAP over UDP with compact binary headers",
                    "MQTT QoS 2 with 4-way handshake",
                    "SOAP over HTTPS"
                ],
                "ans": 1,
                "exp": "CoAP runs over UDP with a 4-byte fixed header, avoiding TCP connection setup/teardown overhead and preserving battery life."
            },
            {
                "q": "When deploying MQTT QoS 1 for financial/safety-critical sensor alerts, what architectural property must the cloud ingestion consumer implement?",
                "options": [
                    "Disable TLS to speed up PUBACK frames",
                    "Idempotent message processing (deduplication by message/sequence ID)",
                    "Switch to UDP broadcast mode",
                    "Store all payloads strictly in volatile RAM"
                ],
                "ans": 1,
                "exp": "QoS 1 guarantees at-least-once delivery, meaning duplicates can arrive after network retries; idempotent consumers prevent duplicate alert triggers."
            },
            {
                "q": "What is the primary purpose of a Cloud Device Shadow in an electronic IoT ecosystem?",
                "options": [
                    "To replace physical ADC calibration on the microcontroller",
                    "To maintain a synchronized virtual JSON state enabling asynchronous reads/commands even when hardware is offline",
                    "To compress video streams using H.265 codecs",
                    "To act as a hardware firewall against DDoS attacks"
                ],
                "ans": 1,
                "exp": "Device Shadows decouple applications from intermittent hardware connectivity by persisting desired and reported states."
            },
            {
                "q": "Why is exponential backoff with random jitter critical when 50,000 electronic devices reconnect after a cloud broker outage?",
                "options": [
                    "It increases payload encryption key length",
                    "It prevents synchronized reconnection storms (thundering herd) from collapsing the recovering broker",
                    "It reduces ADC quantization noise",
                    "It converts PaaS into IaaS automatically"
                ],
                "ans": 1,
                "exp": "Without jitter, thousands of devices retry at identical intervals, causing a thundering-herd self-DDoS on the recovering cloud endpoint."
            }
        ]
    },

    "M2": {
        "id": "M2",
        "short_title": "Module 2: Edge-Cloud Architectures",
        "title": "Module 2: Edge-Cloud Communication and Processing Architectures",
        "badge_name": "Edge-Cloud Optimizer",
        "co_focus": "CO2 & CO3 — Low-Latency Pipelines & Workload Offloading",
        "overview": (
            "Transmitting raw high-frequency sensor or vision streams directly to distant cloud data centers "
            "violates latency budgets and saturates backhaul bandwidth. Module 2 focuses on IoT gateways, "
            "deterministic low-latency protocols (gRPC, WebSockets, DDS, 5G MEC), edge preprocessing, "
            "DAG/DNN workload partitioning, and dynamic offloading policies."
        ),
        "theory_sections": [
            {
                "heading": "2.1 IoT Gateways & Fleet Device Management",
                "content": """
- **Protocol Translation & Aggregation:** Industrial gateways bridge fieldbuses (Modbus, CAN, BLE, Zigbee) to IP/cloud protocols (MQTT/gRPC), normalizing heterogeneous telemetry schemas.
- **Zero-Touch Provisioning & OTA Lifecycle:** Secure Over-the-Air (OTA) firmware updates require **A/B dual-bank flash partitions, cryptographic image signing, and automatic watchdog rollback** so a corrupted update never bricks remote hardware.
- **Fleet Twin & Health Heartbeats:** Monitoring CPU thermal throttling, flash wear leveling, and cellular RSSI across thousands of deployed gateways.
"""
            },
            {
                "heading": "2.2 Low-Latency Communication Frameworks (gRPC, WebSockets, DDS, 5G MEC)",
                "content": """
- **gRPC over HTTP/2 + Protocol Buffers (Protobuf):** Binary serialization shrinks payloads by 3–10x compared to JSON and supports **bidirectional multiplexed streaming** over a single persistent TCP connection.
- **WebSockets:** Full-duplex low-overhead framing ideal for real-time browser control dashboards and sub-50 ms bidirectional actuator commands.
- **DDS (Data Distribution Service):** Brokerless, peer-to-peer pub-sub middleware with fine-grained real-time QoS (deadline, liveliness, reliability) widely used in **ROS 2, autonomous vehicles, and defense electronics**.
- **5G Multi-Access Edge Computing (MEC):** Places compute servers directly at the cellular base station, cutting WAN round-trip latency from ~60–120 ms down to ~5–15 ms.
"""
            },
            {
                "heading": "2.3 Edge Node Analytics & Preprocessing",
                "content": """
- **Signal Conditioning at the Edge:** Applying digital filtering (FIR/IIR, Kalman, Savitzky-Golay), FFT spectral feature extraction, and Z-score / TinyML anomaly triggers locally before transmission.
- **Data Reduction Economics:** Sending extracted vibration fault features instead of raw 20 kHz accelerometer waveforms reduces uplink bandwidth and cloud ingestion costs by **85–98%**.
"""
            },
            {
                "heading": "2.4 Workload Distribution Strategies: Task Partitioning & Dynamic Offloading",
                "content": """
- **DAG-Based & Layer-Wise DNN Partitioning:** Splitting an inference pipeline between an embedded NPU/MCU and an edge/cloud GPU at the layer with the **minimum intermediate activation tensor size** (the "bottleneck layer").
- **Dynamic Offloading Objective:** Minimize composite cost $J = \alpha \cdot T_{total} + (1 - \alpha) \cdot E_{edge}$, where $T_{total} = T_{edge} + T_{tx}(B, SNR) + T_{cloud}$.
- **Adaptive Decision Rules:** Offload heavy inference to the edge/cloud only when wireless bandwidth $B$ is high and battery/thermal headroom favors transmission over local compute; fall back to quantized local TinyML when links degrade.
"""
            },
            {
                "heading": "2.5 Research Case Studies: Edge AI & Distributed Signal Processing",
                "content": """
- **Wearable Healthcare Edge-AI (Continuous ECG):** On-device quantized 1D-CNN detects arrhythmia locally (<15 mW) and only transmits 10-second anomalous waveform windows to the cloud cardiologist dashboard + cloud retraining loop.
- **Distributed Acoustic/Vibration Arrays:** Synchronized edge nodes run local beamforming/STFT and transmit phase-aligned feature summaries to a cloud fusion engine for structural health monitoring.
"""
            }
        ],
        "real_world_examples": [
            {
                "title": "Closed-Loop Industrial Robotic Welding (20 ms Latency Budget)",
                "problem": "A vision-guided robotic arm requires defect detection within 20 ms per frame. Sending 1080p frames to a distant public cloud takes 85 ms RTT.",
                "architecture": "5G MEC Edge GPU running TensorRT inference via gRPC/Protobuf (11 ms total), while only compressed defect snapshots & KPI logs sync asynchronously to the central cloud.",
                "lesson": "Strict real-time loops must terminate at the on-premise/MEC edge; the central cloud handles fleet analytics and model retraining."
            },
            {
                "title": "Smart Factory Bearing Vibration Monitoring",
                "problem": "200 CNC machines sample tri-axial accelerometers at 10 kHz (~480 Mbps raw aggregate traffic).",
                "architecture": "Edge gateways compute rolling RMS, kurtosis, and FFT peak frequencies every second, transmitting only 120-byte Protobuf summaries unless an anomaly threshold trips.",
                "lesson": "Edge DSP preprocessing achieves >95% bandwidth reduction while preserving diagnostic accuracy."
            }
        ],
        "scenario_challenge": {
            "title": "Decision Scenario: DNN Split-Point Selection for Drone Inspection",
            "prompt": (
                "An autonomous power-line inspection drone runs a 12-layer CNN. Layer 2 outputs a 4.2 MB feature map, "
                "Layer 6 outputs a 180 KB feature map (at 45% of total FLOPs), and Layer 10 outputs a 1.1 MB feature map. "
                "The drone has a fluctuating 12 Mbps 5G uplink and tight battery limits. Where should you partition the workload?"
            ),
            "options": [
                "Split at Layer 2 so the cloud does almost all compute regardless of the 4.2 MB transfer",
                "Split at Layer 6 (the bottleneck layer) to minimize wireless transmission energy and latency while offloading 55% of heavy layers",
                "Send raw uncompressed 4K video over JSON/HTTP to the cloud",
                "Split at Layer 10 to maximize intermediate feature size"
            ],
            "correct_index": 1,
            "explanation": (
                "Splitting at Layer 6 exploits the narrowest intermediate activation tensor (180 KB vs 4.2 MB), cutting transmission time by >20x "
                "while still offloading over half of the CNN's computational load to the edge/cloud server."
            )
        },
        "quiz": [
            {
                "q": "Why is A/B dual-partitioning essential for Over-the-Air (OTA) firmware management on remote IoT gateways?",
                "options": [
                    "It doubles the Wi-Fi antenna gain",
                    "It enables atomic failover rollback to the known-good partition if a new firmware image fails boot verification",
                    "It replaces TLS encryption during download",
                    "It eliminates the need for a gateway CPU"
                ],
                "ans": 1,
                "exp": "Dual A/B partitions allow a watchdog timer to revert automatically to the working firmware slot if the newly flashed image crashes."
            },
            {
                "q": "Compared to JSON over HTTP/1.1 REST, why does gRPC over HTTP/2 excel in edge-to-cloud microservice telemetry?",
                "options": [
                    "gRPC uses compact binary Protobuf serialization and multiplexed bidirectional streaming over a single connection",
                    "gRPC requires no network socket",
                    "gRPC sends plain-text XML headers for human readability",
                    "gRPC only works over Bluetooth Low Energy"
                ],
                "ans": 0,
                "exp": "Protobuf binary encoding + HTTP/2 multiplexing significantly lowers serialization CPU cost, payload size, and tail latency."
            },
            {
                "q": "In dynamic computation offloading, when should an edge electronic node execute a quantized local TinyML model instead of offloading to the cloud?",
                "options": [
                    "When wireless SNR/bandwidth drops sharply and transmission latency + radio energy exceed local inference cost",
                    "Whenever the cloud server has unlimited GPU capacity",
                    "Only when the battery is at 100% charge",
                    "Never — cloud offloading is always faster"
                ],
                "ans": 0,
                "exp": "Under degraded wireless links, wireless transmission time and radio power dominate, making local edge execution faster and more energy-efficient."
            },
            {
                "q": "Which communication middleware is brokerless, peer-to-peer, and natively designed for deterministic real-time QoS in ROS 2 and autonomous cyber-physical systems?",
                "options": [
                    "FTP",
                    "DDS (Data Distribution Service)",
                    "SMTP",
                    "POP3"
                ],
                "ans": 1,
                "exp": "DDS provides decentralized peer-to-peer discovery and rich real-time QoS policies (deadline, reliability, history) ideal for CPS."
            },
            {
                "q": "What is the primary engineering benefit of performing FFT spectral extraction on an edge gateway before cloud upload?",
                "options": [
                    "It increases raw telemetry storage bills",
                    "It drastically reduces uplink bandwidth and cloud ingestion load while retaining fault-diagnostic features",
                    "It removes the need for sensor calibration",
                    "It slows down anomaly detection"
                ],
                "ans": 1,
                "exp": "Extracting compact frequency-domain features at the edge avoids streaming redundant high-sample-rate raw waveforms."
            }
        ]
    },

    "M3": {
        "id": "M3",
        "short_title": "Module 3: Virtualization, Security & Scale",
        "title": "Module 3: Cloud Virtualization, Security, and Scalable System Design",
        "badge_name": "Zero-Trust Sentinel",
        "co_focus": "CO4 & CO5 — Containers, Orchestration & Zero-Trust Hardening",
        "overview": (
            "Scaling cloud-electronic systems from a lab prototype to tens of thousands of field devices demands "
            "lightweight container orchestration (Docker, Kubernetes/K3s), specialized time-series storage, "
            "and uncompromising security-by-design (TLS 1.3, X.509 mTLS, Zero-Trust IAM, STRIDE threat modeling, "
            "and large-scale IoT security research)."
        ),
        "theory_sections": [
            {
                "heading": "3.1 Virtual Machines (VMs) vs. Containers in Electronic Systems",
                "content": """
- **Hypervisor Virtual Machines (KVM, VMware, EC2):** Virtualize full hardware and boot a separate Guest OS kernel per VM. Strong kernel isolation, but **heavy RAM footprint (GBs) and slow boot times (15–60 seconds)**.
- **OS-Level Containers (Docker / containerd):** Share the host Linux kernel using **Linux namespaces (isolation) and cgroups (resource limits)**. Sub-second startup, MB-scale footprint, ideal for both cloud microservices and ARM edge gateways (Raspberry Pi / Jetson).
- **Hardware Passthrough:** Containers can selectively bind `/dev/ttyUSB0`, `/dev/i2c-1`, or GPU devices for direct hardware-in-the-loop cloud integration.
"""
            },
            {
                "heading": "3.2 Kubernetes (K8s / K3s), Microservices & Time-Series Storage",
                "content": """
- **Microservice Decomposition:** Separating *Device Ingestion*, *Stream Analytics*, *Alert Engine*, and *Dashboard API* into independent containers allows granular scaling and isolated fault domains.
- **Kubernetes & Edge K3s:** Declarative YAML orchestration providing **self-healing pod restarts, rolling zero-downtime updates, and Horizontal Pod Autoscaling (HPA)**. K3s/KubeEdge strips K8s to <100 MB RAM for edge clusters.
- **Tiered Cloud Storage:** Hot tier (**InfluxDB / TimescaleDB** for millisecond time-series queries) → Warm tier (compressed Parquet) → Cold tier (**Object Storage like AWS S3** for multi-year compliance archival).
"""
            },
            {
                "heading": "3.3 Cloud Security: TLS 1.3, X.509 PKI & Zero-Trust Frameworks",
                "content": """
- **Mutual TLS (mTLS) & X.509 PKI:** Unlike standard web TLS (where only the server proves identity), **mTLS requires every electronic device to present a hardware-backed X.509 certificate** (stored in a TPM 2.0 or Secure Element like ATECC608A) so rogue devices cannot spoof telemetry.
- **Zero-Trust Architecture (NIST SP 800-207):** *"Never trust, always verify."* Enforces **micro-segmentation, least-privilege IAM policies (device A can only publish to `telemetry/deviceA`), short-lived JWT/STS tokens, and continuous attestation**.
"""
            },
            {
                "heading": "3.4 Secure Data Pipelines & Threat Mitigation (STRIDE & Hardening)",
                "content": """
- **STRIDE Threat Modeling:** Systematically analyzing **S**poofing, **T**ampering, **R**epudiation, **I**nformation Disclosure, **D**enial of Service, and **E**levation of Privilege across hardware, radio, gateway, and cloud layers.
- **Defense-in-Depth Controls:** Secure Boot (signed firmware), encryption in-transit (TLS 1.3) + at-rest (AES-256-GCM with KMS key rotation), rate-limiting/WAF against Mirai-style IoT botnet DDoS, and immutable audit logs.
"""
            },
            {
                "heading": "3.5 Research on Large-Scale IoT Security Models",
                "content": """
- **Post-Quantum Cryptography (PQC) for Embedded IoT:** Transitioning from RSA/ECC to NIST-standardized lattice schemes (**ML-KEM / ML-DSA**) while minimizing RAM/flash overhead on constrained MCUs.
- **Decentralized / Blockchain-Assisted PKI:** Eliminating central CA single points of failure for cross-organizational device identity revocation.
- **AI-Driven Intrusion Detection (AI-IDS):** Unsupervised flow-anomaly detectors at the edge/cloud boundary catching zero-day botnet lateral movement.
"""
            }
        ],
        "real_world_examples": [
            {
                "title": "Mirai-Style Smart Meter Botnet Containment",
                "problem": "Compromised residential smart meters begin flooding a utility's cloud MQTT broker with 400,000 fake connections per minute.",
                "architecture": "Edge TLS termination + per-device X.509 CRL/OCSP revocation + API Gateway rate limiting + automated quarantine VLAN for anomalous MAC/cert IDs.",
                "lesson": "Shared static API keys fail catastrophically at scale; per-device mTLS certificates allow surgical revocation without disrupting healthy meters."
            },
            {
                "title": "High-Frequency Semiconductor Fab Telemetry Storage",
                "problem": "5,000 wafer-fab sensors log at 100 Hz (500,000 points/sec) requiring both real-time 5-minute dashboards and 5-year regulatory retention.",
                "architecture": "Kubernetes-orchestrated ingestion microservices writing hot 7-day data to TimescaleDB/InfluxDB and auto-archiving downsampled Parquet partitions to S3 Object Storage.",
                "lesson": "Tiered hot-warm-cold storage achieves millisecond query performance at a fraction of monolithic SQL database costs."
            }
        ],
        "scenario_challenge": {
            "title": "Decision Scenario: Securing a Multi-Tenant Medical IoT Cloud",
            "prompt": (
                "An audit reveals that all 8,000 deployed hospital infusion pumps share a single hardcoded MQTT username/password "
                "and publish to a wildcard topic `hospital/#`. A compromised pump could inject false dosage logs for other wards. "
                "What is the highest-impact Zero-Trust remediation?"
            ),
            "options": [
                "Change the shared password every 90 days and keep the wildcard topic",
                "Issue unique hardware-backed X.509 mTLS certificates per pump and enforce least-privilege IAM policies restricting each cert strictly to `hospital/{ward}/{device_id}`",
                "Disable TLS encryption to make intrusion detection easier",
                "Move the broker from Docker to a single Virtual Machine without changing credentials"
            ],
            "correct_index": 1,
            "explanation": (
                "Unique mTLS certificates eliminate shared-credential compromise, while topic-level least-privilege IAM enforces Zero-Trust micro-segmentation "
                "so no single compromised device can spoof or read another ward's telemetry."
            )
        },
        "quiz": [
            {
                "q": "Why do Docker containers start in sub-second time with far lower memory overhead than traditional Virtual Machines?",
                "options": [
                    "Containers share the host OS kernel via Linux namespaces and cgroups instead of booting a full separate Guest OS",
                    "Containers bypass CPU execution entirely",
                    "Containers automatically disable all networking stacks",
                    "Virtual Machines cannot run Python code"
                ],
                "ans": 0,
                "exp": "Sharing the host kernel eliminates hypervisor and Guest OS duplication, yielding rapid startup and high workload density."
            },
            {
                "q": "In a Zero-Trust IoT-cloud ecosystem, what does Mutual TLS (mTLS) provide beyond standard one-way HTTPS?",
                "options": [
                    "It removes the need for cryptographic keys",
                    "Both the cloud server AND the electronic device cryptographically authenticate each other using X.509 certificates",
                    "It compresses JSON into CSV automatically",
                    "It doubles wireless RF transmission range"
                ],
                "ans": 1,
                "exp": "mTLS guarantees bidirectional identity verification, blocking unauthorized or cloned hardware nodes from connecting."
            },
            {
                "q": "Under the STRIDE threat model, an attacker intercepting and modifying unencrypted sensor readings in transit represents which primary threats?",
                "options": [
                    "Information Disclosure and Tampering",
                    "Only Denial of Service",
                    "Only Elevation of Privilege",
                    "Horizontal Pod Autoscaling"
                ],
                "ans": 0,
                "exp": "Reading confidential telemetry is Information Disclosure; altering payload values in transit is Tampering — both mitigated by TLS 1.3 AEAD encryption."
            },
            {
                "q": "Why are Time-Series Databases (InfluxDB, TimescaleDB) preferred over standard relational tables for high-frequency electronic sensor logs?",
                "options": [
                    "They optimize append-heavy timestamped writes, columnar delta-compression, and automated retention/downsampling policies",
                    "They do not require timestamps",
                    "They prevent Docker containers from restarting",
                    "They automatically encrypt physical PCB traces"
                ],
                "ans": 0,
                "exp": "TSDBs are architected for high write throughput, time-windowed aggregations, and automatic hot-to-cold retention lifecycles."
            },
            {
                "q": "What is the main advantage of deploying K3s instead of full enterprise Kubernetes on ARM-based industrial edge gateways?",
                "options": [
                    "K3s packages a CNCF-compliant Kubernetes distribution into a lightweight binary consuming minimal RAM/CPU",
                    "K3s removes container isolation completely",
                    "K3s only runs on Windows 98",
                    "K3s eliminates the need for TLS security"
                ],
                "ans": 0,
                "exp": "K3s strips legacy cloud-provider bloat to deliver Kubernetes self-healing and rolling updates on resource-constrained edge hardware."
            }
        ]
    },

    "M4": {
        "id": "M4",
        "short_title": "Module 4: Digital Twins, Federated AI & Research",
        "title": "Module 4: Advanced Research Trends in Cloud-Integrated Electronic Systems",
        "badge_name": "Research Innovator",
        "co_focus": "CO5 & CO6 — Digital Twins, Federated Edge AI & Verification",
        "overview": (
            "Postgraduate research in cloud-electronics converges on intelligent, self-synchronizing cyber-physical ecosystems: "
            "bidirectional Digital Twins, privacy-preserving Federated Edge Intelligence, distributed stream analytics "
            "(Kafka/Flink), million-device IoT orchestration, and rigorous experimental verification methodologies."
        ),
        "theory_sections": [
            {
                "heading": "4.1 Digital Twins for Electronic Systems",
                "content": """
- **Beyond Static Simulation:** A **Digital Twin (DT)** is a live, bidirectional virtual replica continuously synchronized with a physical electronic asset (e.g., EV Battery Pack, BLDC Motor, Power Inverter) via real-time telemetry.
- **Synchronization Accuracy & Drift:** Network jitter and packet loss cause **state divergence (RMSE drift)** between the physical asset and virtual twin. State estimators (Extended Kalman Filters / Physics-Informed Neural Networks) compensate for delayed packets.
- **Value Proposition:** Enables *what-if* thermal stress testing, Remaining Useful Life (RUL) prediction, and closed-loop parameter tuning without risking physical hardware damage.
"""
            },
            {
                "heading": "4.2 Federated & Collaborative Edge Intelligence",
                "content": """
- **Privacy-Preserving Distributed Training (FedAvg):** Instead of uploading sensitive raw healthcare/industrial sensor data to the cloud, edge devices train models locally and transmit only **encrypted gradient/weight updates** to an aggregation server: $w^{t+1} = \sum_{k=1}^K \frac{n_k}{n} w_k^{t+1}$.
- **Core PG Research Challenges:**
  - **Non-IID Data Heterogeneity:** Different field nodes see different fault distributions, causing client drift.
  - **Communication Bottlenecks:** Solved via gradient quantization, Top-K sparsification, and asynchronous aggregation.
  - **Byzantine / Poisoning Attacks:** Compromised edge nodes inject malicious gradients; mitigated via **Byzantine-robust aggregators (Krum, Coordinate-wise Median, Trimmed Mean)** + Secure Aggregation.
"""
            },
            {
                "heading": "4.3 Distributed Cloud Analytics for Sensor Networks",
                "content": """
- **Event Streaming Backbone (Apache Kafka):** Partitioned, fault-tolerant commit log decoupling high-velocity sensor ingestion from downstream analytics consumers.
- **Stateful Stream Processing (Apache Flink / Spark Streaming):** Supports **Event-Time processing with Watermarks** (handling out-of-order late sensor packets) and **Tumbling / Sliding / Session Windows** for real-time anomaly detection across 50,000+ sensors.
"""
            },
            {
                "heading": "4.4 Large-Scale IoT Orchestration & Device Management",
                "content": """
- **Geo-Distributed Fleet Control (1M+ Devices):** Hierarchical multi-region brokers, Anycast DNS routing, canary/staged OTA rollouts (1% → 10% → 100% with automated halt on error spike), and policy-as-code compliance auditing.
"""
            },
            {
                "heading": "4.5 Research Methodologies: Modeling, Experimentation & Verification",
                "content": """
- **Reproducible Testbeds:** Combining discrete-event simulators (**CloudSim, iFogSim, NS-3**) with hardware-in-the-loop (HIL) cloud benchmarks.
- **Publishable IEEE Validation Rigor:** Define clear **baselines**, report **tail metrics (p95/p99 latency, not just averages)**, conduct **ablation studies** isolating each architectural module's contribution, and report **95% confidence intervals** across repeated trials.
"""
            }
        ],
        "real_world_examples": [
            {
                "title": "EV Lithium-Ion Battery Pack Digital Twin (Thermal Runaway Prevention)",
                "problem": "Fast-charging EV fleets experience non-uniform cell degradation and rare thermal anomalies across diverse ambient climates.",
                "architecture": "BMS streams cell voltage/temp/current via MQTT+TLS every 500 ms to a cloud electrochemical-thermal Digital Twin running an Extended Kalman Filter (EKF) to estimate State-of-Health (SoH) and trigger safe charge-rate throttling.",
                "lesson": "Combining physics-based EKF models with cloud telemetry keeps State-of-Charge/Health RMSE under 1.5% even during cellular jitter."
            },
            {
                "title": "Multi-Hospital Federated ECG Arrhythmia Detection",
                "problem": "12 hospitals want a shared deep-learning arrhythmia detector, but patient privacy laws forbid centralizing raw ECG waveforms in a public cloud.",
                "architecture": "Flower Federated Learning with Krum Byzantine-robust aggregation and differential privacy noise; each hospital's edge server exchanges only clipped model weights over mTLS.",
                "lesson": "Federated Edge Intelligence achieves near-centralized diagnostic F1-scores while guaranteeing raw biomedical data never leaves hospital premises."
            }
        ],
        "scenario_challenge": {
            "title": "Decision Scenario: Defending a Federated Edge AI Grid Against Poisoned Nodes",
            "prompt": (
                "Your smart-grid Federated Learning deployment aggregates local fault-classifier weights from 20 substation edge gateways. "
                "Security telemetry indicates 3 gateways may be compromised and are injecting inverted gradients to degrade global accuracy. "
                "Which upgrade should you deploy immediately?"
            ),
            "options": [
                "Keep standard FedAvg (weighted arithmetic mean) since 17 nodes are honest",
                "Replace standard FedAvg with a Byzantine-robust aggregator (Coordinate-wise Median / Multi-Krum) combined with mTLS device attestation",
                "Upload all raw confidential substation logs to a public unencrypted bucket",
                "Stop updating the model permanently"
            ],
            "correct_index": 1,
            "explanation": (
                "Standard FedAvg is mathematically vulnerable to even a single arbitrarily scaled poisoned gradient; "
                "Byzantine-robust aggregators (Krum/Median) reject outlier updates while mTLS attestation isolates compromised gateways."
            )
        },
        "quiz": [
            {
                "q": "What fundamentally distinguishes a Digital Twin from a conventional offline MATLAB/SPICE simulation?",
                "options": [
                    "A Digital Twin maintains continuous, bidirectional real-time synchronization with a live physical electronic asset",
                    "A Digital Twin never uses mathematical models",
                    "A Digital Twin runs only without network connectivity",
                    "A Digital Twin replaces physical sensors completely"
                ],
                "ans": 0,
                "exp": "Live bidirectional data synchronization (physical → virtual state estimation and virtual → physical control/insights) defines a true Digital Twin."
            },
            {
                "q": "Why does standard Federated Averaging (FedAvg) suffer from accuracy degradation when edge devices have strongly Non-IID sensor data?",
                "options": [
                    "Local client models drift toward divergent local optima, causing conflicting weight updates during global averaging",
                    "FedAvg transmits raw video streams instead of weights",
                    "Non-IID data automatically disables TLS encryption",
                    "FedAvg requires all sensors to be wired via USB"
                ],
                "ans": 0,
                "exp": "Heterogeneous local distributions induce client drift; techniques like FedProx or personalized FL stabilize convergence."
            },
            {
                "q": "In Apache Flink distributed stream analytics, why are Event-Time Watermarks critical for wireless sensor networks?",
                "options": [
                    "They handle out-of-order and delayed sensor packets accurately based on when the measurement actually occurred",
                    "They encrypt database passwords",
                    "They physically cool edge GPUs",
                    "They replace MQTT brokers"
                ],
                "ans": 0,
                "exp": "Wireless retries cause packets to arrive late/out-of-order; event-time watermarks ensure accurate window aggregations."
            },
            {
                "q": "Why is reporting p99 (99th percentile) latency mandatory alongside mean latency in IEEE cloud-electronic research evaluations?",
                "options": [
                    "Mean latency hides rare tail-latency spikes (garbage collection, jitter, cold starts) that violate real-time CPS deadlines",
                    "p99 latency is always smaller than mean latency",
                    "Mean latency cannot be computed in Python",
                    "p99 latency ignores network delays"
                ],
                "ans": 0,
                "exp": "In cyber-physical systems, even 1% severe latency spikes can trigger control instability; p99 captures worst-case tail behavior."
            },
            {
                "q": "In a 1-million-device IoT orchestration platform, why are canary OTA rollouts (1% → 10% → 100%) used?",
                "options": [
                    "To detect firmware regressions or telemetry drops on a small subset and auto-halt before impacting the entire fleet",
                    "To reduce the total number of devices in the database",
                    "To bypass cryptographic signature verification",
                    "To force all devices to reboot simultaneously"
                ],
                "ans": 0,
                "exp": "Staged canary rollouts contain blast radius and enable automated rollback if fleet health KPIs degrade."
            }
        ]
    }
}
