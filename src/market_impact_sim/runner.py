import math
import random
import matplotlib.pyplot as plt
from pathlib import Path

from .order_book import OrderBook
from .agents import NoiseAgent, ValueAgent, ImpactAgent

RANDOM_SEED = 10
STEPS = 1000
NUM_NOISE_AGENTS = 700
NUM_VALUE_AGENTS = 100
IMPACT_STEP = 500
IMPACT_VOLUME = 2500
IMPACT_VOLUMES = [500 * i for i in range(1, 101)]
ASSETS_DIR = Path("assets")
OUTPUTS_DIR = Path("outputs")
SHOWCASE_IMPACT_VS_BASELINE_PATH = ASSETS_DIR / "impact_vs_baseline.svg"
SHOWCASE_IMPACT_VS_VOLUME_PATH = ASSETS_DIR / "impact_vs_volume.svg"
IMPACT_VS_BASELINE_PATH = OUTPUTS_DIR / "impact_vs_baseline.svg"
IMPACT_VS_VOLUME_PATH = OUTPUTS_DIR / "impact_vs_volume.svg"


def build_oracle(steps):
    if steps < 2:
        return [100]
    oracle = []
    for i in range(steps):
        angle = (2 * math.pi * 2) * i / (steps - 1)
        oracle.append(100 * math.sin(angle) + 100)
    return oracle


def run_simulation(impact, volume, steps=STEPS):
    random.seed(RANDOM_SEED)

    oracle = build_oracle(steps)
    order_book = OrderBook()

    agent_list = []
    for _ in range(NUM_NOISE_AGENTS):
        agent_list.append(NoiseAgent(order_book))
    for _ in range(NUM_VALUE_AGENTS):
        agent_list.append(ValueAgent(order_book, oracle))

    impact_step = IMPACT_STEP if impact else steps + 1
    agent_list.append(ImpactAgent(order_book, volume=volume, impact_step=impact_step))

    random.shuffle(agent_list)

    hist_asks = []
    for step in range(steps):
        for agent in agent_list:
            agent.act(step)

        hist_asks.append(order_book.get_best_sell().price)

    return hist_asks


def mean_abs_impact(volume):
    normal = run_simulation(False, volume)
    impact = run_simulation(True, volume)
    diffs = [abs(a - b) for a, b in zip(normal, impact)]
    return sum(diffs) / len(diffs)


def plot_impact_vs_volume(volumes, output_path=IMPACT_VS_VOLUME_PATH):
    impacts = [mean_abs_impact(volume) for volume in volumes]

    plt.figure()
    plt.plot(volumes, impacts)
    plt.xlabel("Order volume")
    plt.ylabel("Mean absolute impact")
    plt.title("Market impact vs. order volume")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path)
    plt.show()


def plot_impact_vs_baseline(volume=IMPACT_VOLUME, output_path=IMPACT_VS_BASELINE_PATH):
    normal = run_simulation(False, 0)
    impact = run_simulation(True, volume)
    plt.figure()
    plt.plot(normal, label="baseline")
    plt.plot(impact, label="impact")
    plt.axvline(
        IMPACT_STEP,
        color="red",
        linestyle="--",
        linewidth=1.5,
        label="impact order",
    )
    plt.legend(loc="lower left")
    plt.title("Baseline vs. impact price path (sin wave oracle)")
    plt.xlabel("Simulation step")
    plt.ylabel("Best ask price")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path)
    plt.show()


def main():
    plot_impact_vs_baseline()
    plot_impact_vs_volume(IMPACT_VOLUMES)


if __name__ == "__main__":
    main()
