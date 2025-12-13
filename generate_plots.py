import os
import pandas as pd
import matplotlib.pyplot as plt
import argparse


def latest_report_dir(base):
    if not os.path.isdir(base):
        return None
    subdirs = [d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))]
    if not subdirs:
        return None
    return os.path.join(base, sorted(subdirs)[-1])


def main():
    parser = argparse.ArgumentParser(description='Generate plots from experiment_summary.csv')
    parser.add_argument('--report', help='Path to report run directory (e.g., reports/20251210_153045). Defaults to latest run in reports/.')
    args = parser.parse_args()

    reports_base = 'reports'
    report_dir = args.report or latest_report_dir(reports_base)
    if not report_dir:
        print("No report directory found. Run experiments first.")
        raise SystemExit(1)

    CSV = os.path.join(report_dir, 'experiment_summary.csv')
    OUT_DIR = os.path.join(report_dir, 'plots')
    os.makedirs(OUT_DIR, exist_ok=True)

    if not os.path.exists(CSV):
        print(f"CSV file '{CSV}' not found. Run experiments first (it should create {CSV}).")
        raise SystemExit(1)

    df = pd.read_csv(CSV)

    # 1. Delay vs Lambda (Load_Test)
    lt = df[df['Experiment'] == 'Load_Test']
    if not lt.empty:
        plt.figure(figsize=(8, 5))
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
        plt.figure(figsize=(8, 5))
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
        util_b = subset['Util_RouterB'].mean()
        util_s1 = subset['Util_Server1'].mean()
        plt.figure(figsize=(4, 4))
        plt.bar(['Router-B', 'Server-1'], [util_b, util_s1], color=['#1f77b4', '#ff7f0e'])
        plt.ylim(0, 1)
        plt.title(f'Utilization: {exp}')
        plt.ylabel('Utilization')
        plt.savefig(os.path.join(OUT_DIR, f'util_{exp}.png'))
        plt.close()

    print(f"Plots written to {OUT_DIR}")


if __name__ == '__main__':
    main()
