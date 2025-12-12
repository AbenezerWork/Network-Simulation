import simpy
import random
import numpy as np
import yaml
import pandas as pd

# =========================================================================
# 0. CONFIGURATION AND UTILITIES
# =========================================================================


class Packet:
    """Class to track a packet's journey and metrics."""

    def __init__(self, name, arrival_time):
        self.name = name
        self.arrival_time = arrival_time
        self.path = []


# Global Result Trackers
packet_delays = []
packet_loss_count = 0
packet_counter = 0
network_nodes = {}  # Stores SimPy resources, parameters, and busy time tracking


def load_config(file_path='dynamic_network.yaml'):
    """Loads simulation parameters and topology from a YAML file."""
    try:
        with open(file_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except FileNotFoundError:
        print(f"Error: Configuration file '{file_path}' not found. Using Placeholder.")
        # Placeholder for demonstration if file is missing
        yaml_content = """
SIM_CONTROL:
  RANDOM_SEED: 42
  SIM_DURATION: 3000
  PACKET_ARRIVAL_RATE_LAMBDA: 0.5

NETWORK_NODES:
  Router-A:
    TYPE: ROUTER
    CAPACITY: 1
    BUFFER_SIZE_K: 15
    SERVICE_RATE_MU: 1.0
    NEXT_HOP: [Server-1, Router-B]

  Router-B:
    TYPE: ROUTER
    CAPACITY: 1
    BUFFER_SIZE_K: 5
    SERVICE_RATE_MU: 0.7
    NEXT_HOP: [Server-1]

  Server-1:
    TYPE: APPLICATION_SERVER
    CAPACITY: 4
    BUFFER_SIZE_K: 20
    SERVICE_RATE_MU: 1.2
    NEXT_HOP: []
        """
        config = yaml.safe_load(yaml_content)
        return config
    except Exception as e:
        print(f"Error loading YAML configuration: {e}")
        return None

# =========================================================================
# 1. THE PACKET'S JOURNEY (Recursive Process) - WITH UTILIZATION MONITORING
# =========================================================================


def packet_journey(env, packet, current_node_name):
    """
    Models a packet's movement and service through a dynamic node, 
    tracking resource busy time for utilization calculation.
    """
    global packet_loss_count

    node_data = network_nodes[current_node_name]
    node_config = node_data['config']
    resource = node_data['resource']

    buffer_size = node_config['BUFFER_SIZE_K']
    service_rate = node_config['SERVICE_RATE_MU']

    # 1. Check for Buffer Overflow (Packet Drop)
    # The queue is full if requests waiting (resource.count - resource.capacity) >= buffer_size
    if resource.count >= buffer_size + resource.capacity:
        packet_loss_count += 1
        return

    # 2. Request Resource (Enter Queue)
    packet.path.append(current_node_name)

    with resource.request() as req:
        yield req

        # --- UTILIZATION MONITORING START ---
        service_start_time = env.now
        # --- UTILIZATION MONITORING END ---

        # 3. Service Time
        service_time = random.expovariate(service_rate)

        yield env.timeout(service_time)

        # --- UTILIZATION MONITORING START ---
        service_end_time = env.now
        time_in_use = service_end_time - service_start_time
        # Accumulate the time this resource was busy
        node_data['busy_time'] += time_in_use
        # --- UTILIZATION MONITORING END ---

        # 4. Service Complete and Routing
        next_hops = node_config.get('NEXT_HOP', [])

        if not next_hops:
            # Reached the final destination
            total_delay = env.now - packet.arrival_time
            packet_delays.append(total_delay)
            return
        else:
            # Simple Routing: Choose the first destination listed
            next_node_name = next_hops[0]
            # Continue the journey to the next node immediately
            env.process(packet_journey(env, packet, next_node_name))

# =========================================================================
# 2. PACKET GENERATOR PROCESS
# =========================================================================


def packet_generator(env, start_node_name, arrival_rate_lambda):
    """
    Generates new packets into the system at the entry point.
    """
    global packet_counter
    while True:
        inter_arrival_time = random.expovariate(arrival_rate_lambda)
        yield env.timeout(inter_arrival_time)

        packet_counter += 1
        packet = Packet(f"P-{packet_counter}", env.now)

        # Start the journey at the entry node
        env.process(packet_journey(env, packet, start_node_name))

# =========================================================================
# 3. SIMULATION EXECUTION AND RESULTS
# =========================================================================


if __name__ == '__main__':
    import argparse
    import json
    import sys

    parser = argparse.ArgumentParser(description='Run network simulation and output JSON results.')
    parser.add_argument('--config', '-c', default='dynamic_network.yaml', help='Path to YAML config file')
    parser.add_argument('--output', '-o', default='simulation_results.json', help='Path to output JSON file')
    args = parser.parse_args()

    config = load_config(args.config)
    if not config:
        sys.exit(2)

    # Reset globals for a fresh run
    packet_delays.clear()
    packet_loss_count = 0
    packet_counter = 0
    network_nodes.clear()

    # Initialize Global Parameters
    sim_params = config['SIM_CONTROL']
    RANDOM_SEED = sim_params.get('RANDOM_SEED', 42)
    SIM_DURATION = sim_params.get('SIM_DURATION', 3000)
    START_NODE = list(config['NETWORK_NODES'].keys())[0]
    PACKET_ARRIVAL_RATE_LAMBDA = sim_params.get('PACKET_ARRIVAL_RATE_LAMBDA', 0.5)

    random.seed(RANDOM_SEED)

    # 1. Create the SimPy environment
    env = simpy.Environment()

    # 2. Initialize SimPy Resources for ALL nodes and Utilization Tracking
    for name, params in config['NETWORK_NODES'].items():
        network_nodes[name] = {
            'config': params,
            'resource': simpy.Resource(env, capacity=params['CAPACITY']),
            'busy_time': 0.0  # New tracker for utilization monitoring
        }

    # 3. Start the generator process
    env.process(packet_generator(env, START_NODE, PACKET_ARRIVAL_RATE_LAMBDA))

    # 4. Run the simulation
    env.run(until=SIM_DURATION)

    # --- Final Analysis ---
    total_packets = packet_counter
    lost_packets = packet_loss_count
    served_packets = total_packets - lost_packets
    average_delay = float(np.mean(packet_delays)) if packet_delays else 0.0
    loss_rate = (lost_packets / total_packets) if total_packets > 0 else 0.0

    # Utilization per node
    utilizations = {}
    for name, data in network_nodes.items():
        cap = data['config'].get('CAPACITY', 1)
        busy = data.get('busy_time', 0.0)
        util = busy / (SIM_DURATION * cap) if SIM_DURATION > 0 else 0.0
        utilizations[name] = util

    results = {
        'total_packets': int(total_packets),
        'lost_packets': int(lost_packets),
        'served_packets': int(served_packets),
        'average_delay': float(average_delay),
        'loss_rate': float(loss_rate),
        'utilizations': utilizations,
        'sim_duration': SIM_DURATION,
        'random_seed': RANDOM_SEED
    }

    # Write JSON output
    try:
        with open(args.output, 'w') as outf:
            json.dump(results, outf, indent=2)
        print(f"Simulation completed. Results written to {args.output}")
    except Exception as e:
        print(f"Failed to write results to {args.output}: {e}")
        sys.exit(3)
