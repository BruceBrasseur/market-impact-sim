# Market Impact Simulation

A from-scratch order book simulation that measures how a single large order displaces prices. The simulation runs a population of heterogeneous agents (noise traders, value traders, and one large "impact" buyer) against a simple matching engine, then compares the resulting price path to a baseline where the large order never fires.

## Getting started

```bash
pip install -e .
market-impact-sim
```

Running the entry point produces two plots (saved to `outputs/`) and displays them:

1. **Baseline vs. impact price path** for a single run with a 2,500-unit buy order injected at step 500.
2. **Impact vs. order volume sweep** showing mean absolute price displacement across a range of order sizes (500 to 50,000 units).

Pre-generated versions of both plots are checked into `assets/` so you can see results without running anything.

## Results

**Baseline vs. impact (single run)**

![Baseline vs. impact price path](./assets/impact_vs_baseline.svg)

The red dashed line marks the step where the impact order is placed. The gap between the two series after that point is the price displacement caused by the large buy.

**Impact vs. order volume (sweep)**

![Impact vs. order volume](./assets/impact_vs_volume.svg)

Mean absolute displacement grows with order size, roughly in line with the square-root impact law observed in real markets.

## How it works

The simulation has three layers:

**Order book** (`order_book.py`): A price-time priority matching engine built on two heaps (max-heap for bids, min-heap for asks). When a new order arrives, the book resolves any crosses immediately and records top-of-book history.

**Agents** (`agents.py`): Three agent types populate the market:

- *Noise agents* (700 by default) randomly submit buy or sell limit orders near the current spread, each acting with 20% probability per step.
- *Value agents* (100 by default) trade against a known fair-value oracle, buying when the best ask is below fair value and selling when the best bid is above it.
- *Impact agent* (1) places a single large buy order at a predetermined step, priced above the best ask to guarantee execution.

**Runner** (`runner.py`): Orchestrates simulation runs. The fair-value oracle follows a sinusoidal path (`100 * sin(...) + 100`) so the book has non-trivial dynamics even without the impact order. Each run uses a fixed random seed for reproducibility.

## Key parameters

All of these live at the top of `runner.py` and are easy to change:

| Parameter | Default | What it controls |
|---|---|---|
| `NUM_NOISE_AGENTS` | 700 | Background liquidity |
| `NUM_VALUE_AGENTS` | 100 | Mean-reversion pressure |
| `IMPACT_VOLUME` | 2,500 | Size of the shock order |
| `IMPACT_STEP` | 500 | When the shock fires |
| `STEPS` | 1,000 | Total simulation length |
| `RANDOM_SEED` | 10 | Reproducibility seed |

## Project structure

```
src/market_impact_sim/
    order_book.py    # matching engine
    agents.py        # noise, value, and impact agents
    runner.py        # simulation loop, plotting, CLI entry point
assets/              # checked-in example plots
outputs/             # generated at runtime (gitignored)
```

## Requirements

- Python 3.9+
- matplotlib 3.7+