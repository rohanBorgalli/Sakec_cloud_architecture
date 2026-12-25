"""
Gamified Hands-On Simulators for EP26205 (FY PG - M. Tech. Electronics)
Each module features an interactive engineering mission with real-time Plotly telemetry,
PG-level SLA/KPI objectives, and automatic badge/XP unlocks.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def render_module_lab(module_id: str, username: str, db) -> str:
    """Renders the gamified hands-on mission for the selected module and returns a context summary for the AI Mentor."""
    if module_id == "M1":
        return _lab_m1_cloud_architect(username, db)
    elif module_id == "M2":
        return _lab_m2_edge_offload(username, db)
    elif module_id == "M3":
        return _lab_m3_zero_trust_chaos(username, db)
    elif module_id == "M4":
        return _lab_m4_digital_twin_fl(username, db)
    return ""


# ==============================================================================
# MODULE 1 MISSION: Protocol & Elasticity Architect
# ==============================================================================
def _lab_m1_cloud_architect(username: str, db) -> str:
    st.markdown("#### Mission 1: Smart Grid Telemetry Storm — Protocol & Elasticity Architect")
    st.info(
        "**Mission Briefing (FY PG Challenge):** 10,000 distribution transformers suddenly trigger a 10x fault-telemetry burst "
        "under an 8% wireless packet-loss storm. Configure your Cloud Model, Protocol, Auto-Scaling, and Fault Tolerance to achieve:\n"
        "- **p99 Ingestion Latency ≤ 120 ms**  |  **SLA Uptime ≥ 99.9%**  |  **Bandwidth Overhead ≤ 180 KB/s**  |  **Zero Dropped Faults**"
    )

    c1, c2 = st.columns(2)
    with c1:
        service_model = st.selectbox(
            "Cloud Service Tier",
            ["IaaS (Single Static VM)", "PaaS (Auto-Scaling Broker)", "SaaS (Turnkey Fixed-Tier)"],
            index=1,
            key="m1_tier",
        )
        protocol = st.selectbox(
            "Device-to-Cloud Protocol",
            ["HTTP/1.1 REST (JSON)", "MQTT QoS 0 (TCP)", "MQTT QoS 1 (TCP + Idempotent)", "CoAP Confirmable (UDP)"],
            index=2,
            key="m1_proto",
        )
    with c2:
        scaling_mode = st.select_slider(
            "Scaling & Elasticity Policy",
            options=["Manual Static", "Vertical Scale-Up", "Horizontal Auto-Scale (HPA)"],
            value="Horizontal Auto-Scale (HPA)",
            key="m1_scale",
        )
        ha_mode = st.selectbox(
            "Fault-Tolerance Pattern",
            ["Single-AZ (No Failover)", "Multi-AZ Active-Active + DLQ + Backoff Jitter"],
            index=1,
            key="m1_ha",
        )

    burst_factor = st.slider("Simulated Telemetry Burst Multiplier (x normal load)", 1, 15, 10, key="m1_burst")
    pkt_loss = st.slider("Wireless Network Packet Loss (%)", 0, 20, 8, key="m1_loss")

    # Deterministic PG engineering model
    proto_hdr = {
        "HTTP/1.1 REST (JSON)": 480,
        "MQTT QoS 0 (TCP)": 28,
        "MQTT QoS 1 (TCP + Idempotent)": 42,
        "CoAP Confirmable (UDP)": 30,
    }[protocol]

    base_lat = {
        "HTTP/1.1 REST (JSON)": 145,
        "MQTT QoS 0 (TCP)": 38,
        "MQTT QoS 1 (TCP + Idempotent)": 56,
        "CoAP Confirmable (UDP)": 46,
    }[protocol]

    tier_penalty = {"IaaS (Single Static VM)": 55, "PaaS (Auto-Scaling Broker)": 0, "SaaS (Turnkey Fixed-Tier)": 32}[service_model]
    scale_factor = {"Manual Static": 2.4, "Vertical Scale-Up": 1.6, "Horizontal Auto-Scale (HPA)": 0.92}[scaling_mode]
    ha_bonus = 0.0 if "Multi-AZ" in ha_mode else 45.0

    p99_latency = round((base_lat + tier_penalty + ha_bonus + pkt_loss * 3.8 + burst_factor * 4.2) * scale_factor, 1)
    bandwidth_kbps = round((proto_hdr * burst_factor * 0.28) * (1 + pkt_loss / 100.0), 1)
    uptime = 99.96 if ("Multi-AZ" in ha_mode and scaling_mode == "Horizontal Auto-Scale (HPA)") else (
        99.45 if "Multi-AZ" in ha_mode else 97.80
    )
    dropped_faults = 0 if (protocol in ["MQTT QoS 1 (TCP + Idempotent)", "CoAP Confirmable (UDP)"] and "Multi-AZ" in ha_mode) else int(burst_factor * pkt_loss * 1.4)

    passed = (p99_latency <= 120.0) and (uptime >= 99.9) and (bandwidth_kbps <= 180.0) and (dropped_faults == 0)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("p99 Latency", f"{p99_latency} ms", delta="Target ≤ 120 ms", delta_color="normal" if p99_latency <= 120 else "inverse")
    k2.metric("SLA Uptime", f"{uptime:.2f}%", delta="Target ≥ 99.9%", delta_color="normal" if uptime >= 99.9 else "inverse")
    k3.metric("Bandwidth Overhead", f"{bandwidth_kbps} KB/s", delta="Target ≤ 180 KB/s", delta_color="normal" if bandwidth_kbps <= 180 else "inverse")
    k4.metric("Dropped Fault Frames", f"{dropped_faults}", delta="Target = 0", delta_color="normal" if dropped_faults == 0 else "inverse")

    # Plotly Burst Response Timeline
    t = np.arange(0, 60, 1)
    load_curve = np.where((t >= 15) & (t <= 40), burst_factor, 1.0)
    lat_curve = np.where(
        (t >= 15) & (t <= 40),
        p99_latency * (0.85 + 0.15 * np.sin(t / 2.5)),
        base_lat * 0.85 + np.cos(t / 3.0) * 4,
    )
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=t, y=lat_curve, mode="lines+markers", name="p99 Ingestion Latency (ms)", line=dict(color="#1B365D", width=2.5)))
    fig.add_hline(y=120, line_dash="dash", line_color="#DC2626", annotation_text="PG SLA Ceiling (120 ms)")
    fig.update_layout(
        title="Simulated Telemetry Storm: Cloud Ingestion Tail Latency (60s Window)",
        xaxis_title="Time (seconds) — Fault Burst between t=15s and t=40s",
        yaxis_title="p99 Latency (ms)",
        height=320,
        margin=dict(l=20, r=20, t=45, b=20),
        template="plotly_white",
    )
    st.plotly_chart(fig, use_container_width=True)

    kpi_summary = f"p99={p99_latency}ms, Uptime={uptime}%, BW={bandwidth_kbps}KB/s, Drops={dropped_faults}"
    if st.button("Validate & Submit Mission 1 Architecture", type="primary", key="m1_submit"):
        config = {"tier": service_model, "protocol": protocol, "scaling": scaling_mode, "ha": ha_mode, "burst": burst_factor, "loss": pkt_loss}
        db.log_lab_attempt(username, "M1", "Protocol & Elasticity Architect", config, kpi_summary, passed)
        if passed:
            db.update_module_progress(username, "M1", lab_completed=True, award_badge="Cloud-Native Architect")
            st.success("Mission Accomplished! You unlocked the **Cloud-Native Architect** badge (+120 XP).")
            st.balloons()
        else:
            st.warning("SLA targets not yet satisfied. Refine your protocol, horizontal elasticity, or Multi-AZ fault tolerance and retry.")

    return f"Module 1 Mission | Tier={service_model}, Protocol={protocol}, Scaling={scaling_mode}, HA={ha_mode} | {kpi_summary} | Passed={passed}"


# ==============================================================================
# MODULE 2 MISSION: Edge-Cloud Offload Commander
# ==============================================================================
def _lab_m2_edge_offload(username: str, db) -> str:
    st.markdown("#### Mission 2: Autonomous Drone Vision — Edge-Cloud Offload Commander")
    st.info(
        "**Mission Briefing (FY PG Challenge):** A 12-layer CNN inspects high-voltage power lines over a constrained wireless link. "
        "Select the optimal Edge Preprocessing ratio, DNN Split Layer, Serialization protocol, and Network backhaul to meet:\n"
        "- **Total End-to-End Latency ≤ 35 ms**  |  **Edge Energy ≤ 120 mJ/frame**  |  **Uplink Savings ≥ 65%**"
    )

    c1, c2 = st.columns(2)
    with c1:
        split_layer = st.slider("CNN Edge-Cloud Split Layer (0=All Cloud, 12=All Edge)", 0, 12, 6, key="m2_split")
        serialization = st.selectbox("Edge-to-Cloud Serialization & Transport", ["JSON over HTTP/1.1", "Protobuf over gRPC (HTTP/2)", "DDS Binary Real-Time"], index=1, key="m2_ser")
    with c2:
        edge_filter_pct = st.slider("Edge Anomaly/ROI Filtering Reduction (%)", 0, 90, 70, key="m2_filter")
        backhaul = st.selectbox("Wireless Backhaul & Edge Placement", ["4G LTE → Distant Public Cloud", "5G MEC (Base-Station Edge Server)"], index=1, key="m2_net")

    # Realistic non-linear bottleneck profile (Layer 5-7 is the narrowest activation tensor)
    activation_kb_profile = [2400, 3800, 4200, 2900, 1400, 420, 180, 260, 640, 920, 1100, 480, 12]
    raw_kb = activation_kb_profile[split_layer]
    ser_mult = {"JSON over HTTP/1.1": 2.4, "Protobuf over gRPC (HTTP/2)": 0.85, "DDS Binary Real-Time": 0.78}[serialization]
    eff_kb = raw_kb * ser_mult * (1.0 - 0.65 * (edge_filter_pct / 100.0))

    bw_mbps = 45.0 if "5G MEC" in backhaul else 12.0
    rtt_ms = 6.5 if "5G MEC" in backhaul else 48.0

    t_edge = round(2.2 * split_layer, 1)
    t_tx = round((eff_kb * 8.0) / (bw_mbps * 1000.0) * 1000.0 + (rtt_ms if split_layer < 12 else 0.0), 1)
    t_cloud = round(0.55 * (12 - split_layer), 1)
    total_lat = round(t_edge + t_tx + t_cloud, 1)

    edge_energy_mj = round(9.5 * split_layer + 0.09 * eff_kb + (14.0 if "JSON" in serialization else 4.0), 1)
    uplink_savings = round(max(0.0, (1.0 - eff_kb / 2400.0) * 100.0), 1)

    passed = (total_lat <= 35.0) and (edge_energy_mj <= 120.0) and (uplink_savings >= 65.0)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("End-to-End Latency", f"{total_lat} ms", delta="Target ≤ 35 ms", delta_color="normal" if total_lat <= 35 else "inverse")
    k2.metric("Edge Energy / Frame", f"{edge_energy_mj} mJ", delta="Target ≤ 120 mJ", delta_color="normal" if edge_energy_mj <= 120 else "inverse")
    k3.metric("Uplink Data Savings", f"{uplink_savings}%", delta="Target ≥ 65%", delta_color="normal" if uplink_savings >= 65 else "inverse")
    k4.metric("Transmitted Payload", f"{eff_kb:.0f} KB", delta=f"Split @ L{split_layer}")

    # Plotly Latency Budget Breakdown across Split Layers
    layers = list(range(13))
    lat_sweep = []
    for lyr in layers:
        ekb = activation_kb_profile[lyr] * ser_mult * (1.0 - 0.65 * (edge_filter_pct / 100.0))
        tx = (ekb * 8.0) / (bw_mbps * 1000.0) * 1000.0 + (rtt_ms if lyr < 12 else 0.0)
        lat_sweep.append(round(2.2 * lyr + tx + 0.55 * (12 - lyr), 1))

    fig = go.Figure()
    fig.add_trace(go.Bar(x=[f"L{l}" for l in layers], y=lat_sweep, name="Total Latency (ms)", marker_color=["#0F766E" if l == split_layer else "#94A3B8" for l in layers]))
    fig.add_hline(y=35, line_dash="dash", line_color="#DC2626", annotation_text="Real-Time Budget (35 ms)")
    fig.update_layout(
        title="CNN Split-Layer Latency Profile (Selected Layer Highlighted in Teal)",
        xaxis_title="Partition Split Layer (L0 = Full Cloud, L12 = Full Edge)",
        yaxis_title="End-to-End Latency (ms)",
        height=320,
        margin=dict(l=20, r=20, t=45, b=20),
        template="plotly_white",
    )
    st.plotly_chart(fig, use_container_width=True)

    kpi_summary = f"TotalLat={total_lat}ms (Edge={t_edge}, Tx={t_tx}, Cloud={t_cloud}), Energy={edge_energy_mj}mJ, Savings={uplink_savings}%"
    if st.button("Validate & Submit Mission 2 Offloading Policy", type="primary", key="m2_submit"):
        config = {"split_layer": split_layer, "serialization": serialization, "edge_filter_pct": edge_filter_pct, "backhaul": backhaul}
        db.log_lab_attempt(username, "M2", "Edge-Cloud Offload Commander", config, kpi_summary, passed)
        if passed:
            db.update_module_progress(username, "M2", lab_completed=True, award_badge="Edge-Cloud Optimizer")
            st.success("Mission Accomplished! You unlocked the **Edge-Cloud Optimizer** badge (+120 XP).")
            st.balloons()
        else:
            st.warning("Latency, energy, or uplink targets not met. Try targeting the CNN bottleneck layers (L5–L7) with Protobuf/DDS and 5G MEC.")

    return f"Module 2 Mission | Split=L{split_layer}, Transport={serialization}, Filter={edge_filter_pct}%, Backhaul={backhaul} | {kpi_summary} | Passed={passed}"


# ==============================================================================
# MODULE 3 MISSION: Zero-Trust Chaos Defender
# ==============================================================================
def _lab_m3_zero_trust_chaos(username: str, db) -> str:
    st.markdown("#### Mission 3: Industrial Microservice Stack — Zero-Trust Chaos Defender")
    st.info(
        "**Mission Briefing (FY PG Challenge):** A Mirai-style botnet spoofing attack AND a sudden worker-node crash strike your "
        "smart-factory cloud simultaneously. Harden your compute, storage, and Zero-Trust stack to achieve:\n"
        "- **Security Resilience ≥ 90%**  |  **Auto-Recovery MTTR ≤ 8 sec**  |  **Cold-Start Footprint ≤ 250 MB**  |  **All 4 STRIDE Threats Blocked**"
    )

    c1, c2 = st.columns(2)
    with c1:
        runtime = st.selectbox("Compute & Orchestration Runtime", ["Monolithic Hypervisor VM", "Single Docker Container", "K3s / Kubernetes Replicated Microservices (HPA)"], index=2, key="m3_rt")
        storage = st.selectbox("Sensor Telemetry Storage Tier", ["Single Unencrypted MySQL Table", "Encrypted Time-Series DB (InfluxDB/TimescaleDB) + S3 Cold Tier"], index=1, key="m3_st")
    with c2:
        auth_sec = st.selectbox("Identity & Transport Security", ["Plain TCP + Shared API Key", "One-Way HTTPS + Static Password", "TLS 1.3 + Hardware X.509 mTLS + Zero-Trust Least-Privilege IAM"], index=2, key="m3_sec")
        mitigation = st.multiselect(
            "Active Threat Mitigations (Select all applicable)",
            ["Signed Firmware / Secure Boot", "STRIDE Rate-Limiting & WAF", "Per-Device Cert Revocation (OCSP/CRL)", "Immutable Audit Logging"],
            default=["Signed Firmware / Secure Boot", "STRIDE Rate-Limiting & WAF", "Per-Device Cert Revocation (OCSP/CRL)"],
            key="m3_mit",
        )

    mttr_sec = {"Monolithic Hypervisor VM": 58.0, "Single Docker Container": 19.0, "K3s / Kubernetes Replicated Microservices (HPA)": 3.2}[runtime]
    footprint_mb = {"Monolithic Hypervisor VM": 2048, "Single Docker Container": 140, "K3s / Kubernetes Replicated Microservices (HPA)": 185}[runtime]

    sec_base = {"Plain TCP + Shared API Key": 22, "One-Way HTTPS + Static Password": 56, "TLS 1.3 + Hardware X.509 mTLS + Zero-Trust Least-Privilege IAM": 80}[auth_sec]
    sec_bonus = len(mitigation) * 5 + (5 if "Encrypted" in storage else 0)
    sec_score = min(100, sec_base + sec_bonus)

    threats = {
        "Device Spoofing (S)": "mTLS" in auth_sec,
        "Data Tampering (T)": "TLS 1.3" in auth_sec and "Encrypted" in storage,
        "Botnet DDoS (D)": "STRIDE Rate-Limiting & WAF" in mitigation and "K3s" in runtime,
        "Lateral Movement (E)": "Zero-Trust" in auth_sec and "Per-Device Cert Revocation (OCSP/CRL)" in mitigation,
    }
    blocked_cnt = sum(1 for v in threats.values() if v)
    passed = (sec_score >= 90) and (mttr_sec <= 8.0) and (footprint_mb <= 250) and (blocked_cnt == 4)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Security Resilience", f"{sec_score}%", delta="Target ≥ 90%", delta_color="normal" if sec_score >= 90 else "inverse")
    k2.metric("Failover MTTR", f"{mttr_sec} s", delta="Target ≤ 8 s", delta_color="normal" if mttr_sec <= 8 else "inverse")
    k3.metric("Memory Footprint", f"{footprint_mb} MB", delta="Target ≤ 250 MB", delta_color="normal" if footprint_mb <= 250 else "inverse")
    k4.metric("STRIDE Threats Blocked", f"{blocked_cnt}/4", delta="Target 4/4", delta_color="normal" if blocked_cnt == 4 else "inverse")

    # Plotly Resilience Radar Chart
    radar_cats = ["Authentication", "Encryption", "Pod Self-Healing", "DDoS Resilience", "Storage Scalability"]
    radar_vals = [
        98 if "mTLS" in auth_sec else (55 if "HTTPS" in auth_sec else 15),
        96 if ("TLS 1.3" in auth_sec and "Encrypted" in storage) else 40,
        95 if "K3s" in runtime else (55 if "Docker" in runtime else 20),
        92 if ("STRIDE Rate-Limiting & WAF" in mitigation and "K3s" in runtime) else 35,
        94 if "Time-Series" in storage else 38,
    ]
    fig = go.Figure(data=go.Scatterpolar(r=radar_vals + [radar_vals[0]], theta=radar_cats + [radar_cats[0]], fill="toself", line_color="#1B365D", fillcolor="rgba(27, 54, 93, 0.22)"))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        title="Cloud-Electronic Architecture Resilience Radar",
        height=330,
        margin=dict(l=30, r=30, t=45, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)

    kpi_summary = f"SecResilience={sec_score}%, MTTR={mttr_sec}s, Footprint={footprint_mb}MB, STRIDE_Blocked={blocked_cnt}/4"
    if st.button("Validate & Submit Mission 3 Zero-Trust Stack", type="primary", key="m3_submit"):
        config = {"runtime": runtime, "storage": storage, "auth_sec": auth_sec, "mitigation": mitigation}
        db.log_lab_attempt(username, "M3", "Zero-Trust Chaos Defender", config, kpi_summary, passed)
        if passed:
            db.update_module_progress(username, "M3", lab_completed=True, award_badge="Zero-Trust Sentinel")
            st.success("Mission Accomplished! You unlocked the **Zero-Trust Sentinel** badge (+120 XP).")
            st.balloons()
        else:
            st.warning("Some STRIDE attacks breached the stack or MTTR exceeded 8s. Enable K3s orchestration, mTLS/Zero-Trust IAM, TSDB encryption, and active mitigations.")

    return f"Module 3 Mission | Runtime={runtime}, Storage={storage}, Security={auth_sec}, Mitigations={mitigation} | {kpi_summary} | Passed={passed}"


# ==============================================================================
# MODULE 4 MISSION: Digital Twin & Federated Edge AI Research Sandbox
# ==============================================================================
def _lab_m4_digital_twin_fl(username: str, db) -> str:
    st.markdown("#### Mission 4: EV Battery Digital Twin & Byzantine-Robust Federated Edge AI Lab")
    st.info(
        "**Mission Briefing (FY PG Research Challenge):** Tune both an **EV Battery Pack Digital Twin** (under network jitter) "
        "and a **Multi-Node Federated Edge AI** cluster (with 20% poisoned edge nodes) to achieve:\n"
        "- **Digital Twin State RMSE ≤ 1.8%**  |  **Federated Model Accuracy ≥ 88%**  |  **Raw Data Privacy = 100% Preserved**"
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**A. Digital Twin Synchronization Controls**")
        sync_ms = st.slider("Telemetry Sync Interval (ms)", 100, 2000, 400, step=100, key="m4_sync")
        jitter_ms = st.slider("Simulated WAN Network Jitter (ms)", 10, 300, 80, step=10, key="m4_jit")
        use_ekf = st.checkbox("Enable Extended Kalman Filter (EKF) State Compensation", value=True, key="m4_ekf")
    with c2:
        st.markdown("**B. Federated Edge Intelligence Controls**")
        aggregator = st.selectbox("Federated Aggregation Strategy", ["Standard FedAvg (Vulnerable to Poisoning)", "Byzantine-Robust Multi-Krum / Coordinate Median"], index=1, key="m4_agg")
        fl_rounds = st.slider("Federated Communication Rounds", 5, 30, 18, key="m4_rnd")
        poisoned_pct = st.slider("Compromised / Poisoned Edge Nodes (%)", 0, 35, 20, step=5, key="m4_pois")

    # 1. Digital Twin Simulation (EV Battery Thermal/SoC Curve)
    rng = np.random.default_rng(42)
    t = np.linspace(0, 100, 60)
    true_temp = 28.0 + 18.0 * (1 - np.exp(-t / 35.0)) + 1.2 * np.sin(t / 7.0)
    drift_scale = (sync_ms / 1000.0) * 1.9 + (jitter_ms / 100.0) * 1.1
    if use_ekf:
        drift_scale *= 0.38
    twin_temp = true_temp + rng.normal(0, drift_scale, size=len(t))
    rmse_pct = round(float(np.sqrt(np.mean((true_temp - twin_temp) ** 2)) / np.mean(true_temp) * 100.0), 2)

    # 2. Federated Learning Convergence Simulation
    rounds = np.arange(1, fl_rounds + 1)
    if "Multi-Krum" in aggregator:
        fl_acc_curve = 58.0 + 35.5 * (1 - np.exp(-rounds / 5.5)) - (poisoned_pct * 0.08)
    else:
        poison_hit = poisoned_pct * 1.15
        fl_acc_curve = 58.0 + (32.0 - poison_hit) * (1 - np.exp(-rounds / 6.0))
    fl_acc_curve = np.clip(fl_acc_curve, 35.0, 96.5)
    final_acc = round(float(fl_acc_curve[-1]), 1)

    passed = (rmse_pct <= 1.8) and (final_acc >= 88.0)

    k1, k2, k3 = st.columns(3)
    k1.metric("Digital Twin RMSE Drift", f"{rmse_pct}%", delta="Target ≤ 1.8%", delta_color="normal" if rmse_pct <= 1.8 else "inverse")
    k2.metric("Federated Global Accuracy", f"{final_acc}%", delta="Target ≥ 88%", delta_color="normal" if final_acc >= 88 else "inverse")
    k3.metric("Raw Edge Data Privacy", "100% Local", delta="Zero Raw Upload")

    p1, p2 = st.columns(2)
    with p1:
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(x=t, y=true_temp, mode="lines", name="Physical EV Battery (°C)", line=dict(color="#0F766E", width=2.5)))
        fig1.add_trace(go.Scatter(x=t, y=twin_temp, mode="lines+markers", name="Cloud Digital Twin (°C)", line=dict(color="#1B365D", width=1.8, dash="dot")))
        fig1.update_layout(title="Physical vs. Cloud Digital Twin Sync", xaxis_title="Time (s)", yaxis_title="Cell Temp (°C)", height=300, margin=dict(l=15, r=15, t=40, b=15), template="plotly_white")
        st.plotly_chart(fig1, use_container_width=True)
    with p2:
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=rounds, y=fl_acc_curve, mode="lines+markers", name=aggregator.split("(")[0].strip(), line=dict(color="#7C3AED", width=2.5)))
        fig2.add_hline(y=88, line_dash="dash", line_color="#16A34A", annotation_text="Target Accuracy (88%)")
        fig2.update_layout(title="Federated Edge AI Convergence under Poisoning", xaxis_title="Communication Round", yaxis_title="Global Accuracy (%)", height=300, margin=dict(l=15, r=15, t=40, b=15), template="plotly_white")
        st.plotly_chart(fig2, use_container_width=True)

    kpi_summary = f"Twin_RMSE={rmse_pct}%, FL_Accuracy={final_acc}%, Aggregator={aggregator}, EKF={use_ekf}"
    if st.button("Validate & Submit Mission 4 Research Experiment", type="primary", key="m4_submit"):
        config = {"sync_ms": sync_ms, "jitter_ms": jitter_ms, "use_ekf": use_ekf, "aggregator": aggregator, "fl_rounds": fl_rounds, "poisoned_pct": poisoned_pct}
        db.log_lab_attempt(username, "M4", "Digital Twin & Federated AI Lab", config, kpi_summary, passed)
        if passed:
            db.update_module_progress(username, "M4", lab_completed=True, award_badge="Research Innovator")
            st.success("Mission Accomplished! You unlocked the **Research Innovator** badge (+120 XP).")
            st.balloons()
        else:
            st.warning("Research KPIs not yet reached. Enable EKF compensation with lower sync intervals and switch to Multi-Krum Byzantine-robust aggregation.")

    return f"Module 4 Mission | Sync={sync_ms}ms, Jitter={jitter_ms}ms, EKF={use_ekf}, FL={aggregator}, Rounds={fl_rounds}, Poisoned={poisoned_pct}% | {kpi_summary} | Passed={passed}"
