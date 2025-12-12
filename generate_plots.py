import os
import pandas as pd
import matplotlib.pyplot as plt

# Simple plotting utility for experiment_summary.csv
REPORT_DIR = 'reports'
CSV = os.path.join(REPORT_DIR, 'experiment_summary.csv')
OUT_DIR = os.path.join(REPORT_DIR, 'plots')

os.makedirs(OUT_DIR, exist_ok=True)

if not os.path.exists(CSV):
    print(f"CSV file '{CSV}' not found. Run experiments first (it should create {CSV}).")
    raise SystemExit(1)

df = pd.read_csv(CSV)

# 1. Delay vs Lambda (Load_Test)
lt = df[df['Experiment'] == 'Load_Test']
if not lt.empty:
    plt.figure(figsize=(8,5))
    plt.plot(lt['Lambda'], lt['Avg_Delay_s'], marker='o')
    plt.xlabel('Lambda (arrival rate)')
    plt.ylabel('Average delay (s)')
    plt.title('Load Test: Avg Delay vs Lambda')
    plt.grid(True)
    plt.savefig(os.path.join(OUT_DIR, 'loadtest_delay_vs_lambda.png'))
    plt.close()

# 2. Loss vs Buffer (Buffer_Sweep)
bs = df[df['Experiment'] == 'Buffer_Sweep']
if not bs.empty:
    plt.figure(figsize=(8,5))
    plt.plot(bs['K_B'], bs['Loss_Rate'], marker='o')
    plt.xlabel('Router-B Buffer Size (K)')
    plt.ylabel('Loss Rate')
    plt.title('Buffer Sweep: Loss Rate vs Buffer Size')
    plt.grid(True)
    plt.savefig(os.path.join(OUT_DIR, 'buffer_loss_vs_k.png'))
    plt.close()

# 3. Utilization Bar per Experiment (Router-B & Server-1)
exps = df['Experiment'].unique()
for exp in exps:
    subset = df[df['Experiment'] == exp]
    if subset.empty:
        continue
    # plot average utilization values for Router-B and Server-1 (mean if multiple rows)
    util_b = subset['Util_RouterB'].mean()
    util_s1 = subset['Util_Server1'].mean()
    plt.figure(figsize=(4,4))
    plt.bar(['Router-B', 'Server-1'], [util_b, util_s1], color=['#1f77b4', '#ff7f0e'])
    plt.ylim(0,1)
    plt.title(f'Utilization: {exp}')
    plt.ylabel('Utilization')
    plt.savefig(os.path.join(OUT_DIR, f'util_{exp}.png'))
    plt.close()

print(f"Plots written to {OUT_DIR}")
