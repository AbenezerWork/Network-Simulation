# Network Simulation Mini-Project

This project demonstrates simulation and modeling for network performance evaluation. It aligns with the provided mini-project guideline. Use this README as a working outline and checklist toward the final 15-page report.

## How to run
- Install deps: `pip install -r requirements.txt`
- Run experiments (creates timestamped run folder under `reports/`):
  - `python run_experiments.py`
  - or specify a run folder name: `python run_experiments.py --run-dir my_run`
- Generate plots for a given run (defaults to latest run):
  - `python generate_plots.py`
  - or choose a run: `python generate_plots.py --report reports/<timestamp>`
- Outputs per run: `reports/<timestamp>/experiment_summary.csv`, per-run JSONs under `reports/<timestamp>/results/`, plots under `reports/<timestamp>/plots/`.

## Report outline (map to guideline sections)
1. Introduction
   - Topic: Network traffic simulation and bottleneck analysis.
   - Objectives: apply discrete-event simulation to evaluate delay/loss/utilization; test mitigations (service rate, buffer size, capacity); produce insights.
2. Problem Definition
   - Real-life scenario: simple routed network with an ingress, multiple routers, and two servers; Router-B acts as potential bottleneck.
   - Assumptions: exponential arrivals/services; static routing; single path per packet (first next-hop); finite buffers; no retransmissions.
   - Constraints: simplified topology; no adaptive routing; fixed service distributions.
3. Conceptual Model
   - Describe nodes (Ingress, Router-A/B/C/D, Server-1/2), queues, service rates, buffers, capacities, next-hop rules.
   - Include a block/flow diagram of the topology and packet flow.
   - Variables: arrival rate λ, service rates μ per node, buffer sizes K, capacities c, loss count, delay per packet, utilizations.
4. Data Collection and Input Analysis
   - Inputs are configurable parameters (YAML); note placeholder/default values.
   - If you add empirical traces, document source and preprocessing.
   - Note distributions: exponential inter-arrival and service times (justify or replace with fitted distributions if data available).
5. Simulation Design
   - Technique: discrete-event simulation (SimPy).
   - Tools: Python 3, simpy, numpy, pandas, matplotlib, PyYAML.
   - Implementation: `simulation.py` loads YAML, builds resources, runs packet generator and journeys, records delay/loss/utilization.
6. Model Verification and Validation
   - Verification ideas: unit tests for buffer/drop logic, routing; conservation of packets (served + lost = generated); repeatability with seeds.
   - Validation ideas: compare utilization vs analytical M/M/1/K where applicable; sanity-check delay trends vs load.
7. Experimentation
   - Implemented experiments (in `run_experiments.py`):
     - Load_Test (λ sweep 0.1–1.5)
     - Mitigation (baseline, faster μ, larger K)
     - Buffer_Sweep (K variants)
     - CapA_* (Router-A capacity variants)
     - ServiceSweep_mu_* (router μ variants)
     - High_Load_Stress (λ near/over capacity)
     - Failure_RouterB (degraded μ, K=0)
   - Each run writes per-run JSON + aggregated CSV into a timestamped folder.
8. Results and Analysis
   - Use `generate_plots.py` outputs plus CSV/JSON to craft tables/plots: delay vs λ, loss vs K, utilization bars.
   - Interpret bottlenecks, tipping points, and mitigation efficacy.
9. Conclusion
   - Summarize findings, limitations (e.g., simplistic routing, exponential assumptions), and future improvements (probabilistic routing, retransmissions, alternative distributions).
10. Documentation and Appendices
    - Include code (this repo), configs (YAML), run artifacts (reports/<timestamp>/), and usage steps.


## Notes
- `dynamic_network.yaml` can be edited per scenario; `run_experiments.py` rewrites it per run.
- Each run is isolated under `reports/<timestamp>/` for easy comparison.
