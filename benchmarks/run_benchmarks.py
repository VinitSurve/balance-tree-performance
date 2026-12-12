import csv
import platform
import random
import statistics
import sys
import time
import tracemalloc
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Ensure imports like `from app.avl import AVLTree` work even when run directly.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.avl import AVLTree
from app.bst import BST

BASE_SEED = 2026
TRIALS = 5
INPUT_SIZES = [100, 250, 500, 800, 2000, 5000]
WORKLOADS = ["random", "sorted_asc", "sorted_desc", "mixed"]

REPORTS_DIR = PROJECT_ROOT / "reports"
CSV_PATH = REPORTS_DIR / "benchmark_results.csv"
RUNTIME_PLOT_PATH = REPORTS_DIR / "runtime_comparison.png"
HEIGHT_MEMORY_PLOT_PATH = REPORTS_DIR / "height_memory_comparison.png"


def _build_lookups(size):
    """Create keys to test searching in the tree.
    Includes ~50% existing keys and ~50% missing keys on both sides of the range.
    """
    hits = list(range(0, size, 2))
    misses_needed = size - len(hits)
    low_count = misses_needed // 2
    high_count = misses_needed - low_count
    # Use misses both below 0 and above size so skewed left/right trees work symmetrically.
    low_misses = [-2 * i - 1 for i in range(low_count)]
    high_misses = [size + 2 * i for i in range(high_count)]
    return hits + low_misses + high_misses


def build_workload(workload, size, seed):
    """Generate a reproducible list of (operation, key) steps for one benchmark run.
    Built ahead of time so random-number generation is not counted in tree timings.
    """
    rng = random.Random(seed)

    if workload == "random":
        keys = list(range(size))
        rng.shuffle(keys)
        lookups = _build_lookups(size)
        rng.shuffle(lookups)
        return [("insert", k) for k in keys] + [("search", k) for k in lookups]

    if workload == "sorted_asc":
        # Ascending keys force an unbalanced BST to grow into a right-leaning chain.
        keys = list(range(size))
        lookups = _build_lookups(size)
        return [("insert", k) for k in keys] + [("search", k) for k in lookups]

    if workload == "sorted_desc":
        # Descending keys force an unbalanced BST to grow into a left-leaning chain.
        keys = list(range(size - 1, -1, -1))
        lookups = _build_lookups(size)
        return [("insert", k) for k in keys] + [("search", k) for k in lookups]

    if workload == "mixed":
        # Start with half the keys present, then run a random mix of updates and lookups.
        initial_keys = rng.sample(range(size * 2), size // 2)
        ops = [("insert", k) for k in initial_keys]
        for _ in range(size):
            roll = rng.random()
            key = rng.randrange(size * 2)
            if roll < 0.40:
                ops.append(("insert", key))
            elif roll < 0.65:
                ops.append(("delete", key))
            else:
                ops.append(("search", key))
        return ops

    raise ValueError(f"Unknown workload: {workload}")


def execute_ops(tree_cls, ops, verify=False):
    """Run all operations on a fresh tree and optionally check against Python's set.
    Returns the populated tree instance so height and structure can be inspected.
    """
    tree = tree_cls()
    oracle = set() if verify else None

    for op, key in ops:
        if op == "insert":
            tree.insert(key)
            if oracle is not None:
                oracle.add(key)
        elif op == "delete":
            tree.delete(key)
            if oracle is not None:
                oracle.discard(key)
        elif op == "search":
            found = tree.search(key)
            if oracle is not None and found != (key in oracle):
                raise AssertionError(f"Search mismatch for key {key}")

    if verify:
        if not tree.is_valid():
            raise AssertionError(f"{tree_cls.__name__} invariant check failed")
        if tree.inorder() != sorted(oracle):
            raise AssertionError(f"{tree_cls.__name__} inorder oracle mismatch")

    return tree


def measure_configuration(tree_cls, workload, size):
    """Benchmark one tree, workload, and size across multiple trials.
    Returns timing stats, planned/completed trials, memory, height, and status.
    """
    runtimes_ms = []
    tree_name = "BST" if tree_cls is BST else "AVL"

    # Run timed trials cleanly without tracemalloc active so timings stay accurate.
    for trial in range(TRIALS):
        ops = build_workload(workload, size, BASE_SEED + trial)
        try:
            start = time.perf_counter()
            execute_ops(tree_cls, ops, verify=False)
            elapsed_ms = (time.perf_counter() - start) * 1000.0
            runtimes_ms.append(elapsed_ms)
        except RecursionError:
            # Record exact completed trials cleanly instead of masking RecursionError.
            return {
                "tree_type": tree_name,
                "workload": workload,
                "size": size,
                "planned_trials": TRIALS,
                "completed_trials": len(runtimes_ms),
                "operation_count": "NA",
                "median_ms": "NA",
                "mean_ms": "NA",
                "min_ms": "NA",
                "max_ms": "NA",
                "peak_memory_kb": "NA",
                "final_height": "NA",
                "correctness": "RecursionError",
            }

    # Measure peak memory and verify correctness on trial 0 outside timing runs.
    ops = build_workload(workload, size, BASE_SEED)
    try:
        tracemalloc.start()
        execute_ops(tree_cls, ops, verify=False)
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        verified_tree = execute_ops(tree_cls, ops, verify=True)
        final_height = verified_tree.height()
        correctness = "PASS"
    except RecursionError:
        if tracemalloc.is_tracing():
            tracemalloc.stop()
        return {
            "tree_type": tree_name,
            "workload": workload,
            "size": size,
            "planned_trials": TRIALS,
            "completed_trials": len(runtimes_ms),
            "operation_count": "NA",
            "median_ms": "NA",
            "mean_ms": "NA",
            "min_ms": "NA",
            "max_ms": "NA",
            "peak_memory_kb": "NA",
            "final_height": "NA",
            "correctness": "RecursionError",
        }

    return {
        "tree_type": tree_name,
        "workload": workload,
        "size": size,
        "planned_trials": TRIALS,
        "completed_trials": len(runtimes_ms),
        "operation_count": len(ops),
        "median_ms": round(statistics.median(runtimes_ms), 4),
        "mean_ms": round(statistics.mean(runtimes_ms), 4),
        "min_ms": round(min(runtimes_ms), 4),
        "max_ms": round(max(runtimes_ms), 4),
        "peak_memory_kb": round(peak_bytes / 1024.0, 2),
        "final_height": final_height,
        "correctness": correctness,
    }


def write_csv(rows, path):
    """Write all benchmark result dictionaries to a structured CSV file.
    Used so reports and charts can reference exact reproducible measurements.
    """
    fieldnames = [
        "tree_type",
        "workload",
        "size",
        "planned_trials",
        "completed_trials",
        "operation_count",
        "median_ms",
        "mean_ms",
        "min_ms",
        "max_ms",
        "peak_memory_kb",
        "final_height",
        "correctness",
    ]
    with open(path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _series(rows, tree_type, workload, field):
    """Extract (x_sizes, y_values) pairs for plotting one tree and workload.
    Skips rows marked 'NA' (such as BST RecursionError runs) so lines stop cleanly.
    """
    xs = []
    ys = []
    for row in rows:
        if (
            row["tree_type"] == tree_type
            and row["workload"] == workload
            and row[field] != "NA"
        ):
            xs.append(row["size"])
            ys.append(float(row[field]))
    return xs, ys


def generate_plots(rows):
    """Create labelled PNG graphs for runtime, height, and peak memory.
    Saves both figures into the reports/ directory for the analysis report.
    """
    titles = {
        "random": "Random Keys (Insert + Search)",
        "sorted_asc": "Ascending Sorted Keys (Adversarial)",
        "sorted_desc": "Descending Sorted Keys (Adversarial)",
        "mixed": "Mixed Workload (Insert / Delete / Search)",
    }

    # Build a 2x2 grid comparing BST vs. AVL median runtimes per workload.
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.5))
    for ax, workload in zip(axes.flat, WORKLOADS):
        bst_x, bst_y = _series(rows, "BST", workload, "median_ms")
        avl_x, avl_y = _series(rows, "AVL", workload, "median_ms")

        ax.plot(bst_x, bst_y, marker="o", linewidth=2, color="#d9534f", label="BST (Unbalanced)")
        ax.plot(avl_x, avl_y, marker="s", linewidth=2, color="#2b6cb0", label="AVL Tree (Balanced)")
        ax.set_title(titles[workload], fontsize=11, fontweight="bold")
        ax.set_xlabel("Input Size (N)")
        ax.set_ylabel("Median Runtime (ms)")
        ax.grid(True, linestyle="--", alpha=0.45)
        ax.legend(fontsize=9)

        # Label where unbalanced BST hits Python's recursion depth limit.
        if len(bst_x) < len(INPUT_SIZES) and bst_x:
            ax.annotate(
                f"BST stops at N={bst_x[-1]}\n(RecursionError at N>=2000)",
                xy=(bst_x[-1], bst_y[-1]),
                xytext=(bst_x[-1] + 500, bst_y[-1] * 0.72),
                arrowprops={"arrowstyle": "->", "color": "#d9534f"},
                fontsize=8.5,
                color="#a94442",
            )

    fig.suptitle(
        "BST vs. AVL Tree Median Runtime Comparison (5 Trials, Reproducible Seeds)",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(RUNTIME_PLOT_PATH, dpi=220)
    plt.close(fig)

    # Build side-by-side subplots for final tree height and peak memory.
    fig2, (ax_h, ax_m) = plt.subplots(1, 2, figsize=(12, 4.8))

    for workload, style, label_suffix in [
        ("sorted_asc", "-", "Sorted Asc"),
        ("random", "--", "Random"),
    ]:
        bx, by = _series(rows, "BST", workload, "final_height")
        ax, ay = _series(rows, "AVL", workload, "final_height")
        ax_h.plot(
            bx, by, marker="o", linestyle=style, color="#d9534f",
            label=f"BST ({label_suffix})",
        )
        ax_h.plot(
            ax, ay, marker="s", linestyle=style, color="#2b6cb0",
            label=f"AVL ({label_suffix})",
        )

    ax_h.set_title("Tree Height vs. Input Size", fontsize=11, fontweight="bold")
    ax_h.set_xlabel("Input Size (N)")
    ax_h.set_ylabel("Final Tree Height (nodes)")
    ax_h.grid(True, linestyle="--", alpha=0.45)
    ax_h.legend(fontsize=8.5)

    bx_rand, by_rand = _series(rows, "BST", "random", "final_height")
    ax_sorted, ay_sorted = _series(rows, "AVL", "sorted_asc", "final_height")
    if bx_rand and ax_sorted:
        ax_h.annotate(
            f"At N={int(bx_rand[-1])}: BST(Rand)={int(by_rand[-1])}, AVL(Sorted)={int(ay_sorted[-1])}",
            xy=(ax_sorted[-1], ay_sorted[-1]),
            xytext=(1900, 140),
            arrowprops={"arrowstyle": "->", "color": "#2b6cb0"},
            fontsize=8.5,
            color="#1a365d",
        )

    mx_bst, my_bst = _series(rows, "BST", "random", "peak_memory_kb")
    mx_avl, my_avl = _series(rows, "AVL", "random", "peak_memory_kb")
    ax_m.plot(
        mx_bst, my_bst, marker="o", linewidth=2, color="#d9534f",
        label="BST (Random)",
    )
    ax_m.plot(
        mx_avl, my_avl, marker="s", linewidth=2, color="#2b6cb0",
        label="AVL (Random)",
    )
    ax_m.set_title("Peak Memory Usage (tracemalloc, Random Workload)", fontsize=11, fontweight="bold")
    ax_m.set_xlabel("Input Size (N)")
    ax_m.set_ylabel("Peak Memory (KiB)")
    ax_m.grid(True, linestyle="--", alpha=0.45)
    ax_m.legend(fontsize=9)

    fig2.suptitle(
        "BST vs. AVL Tree Height and Memory Comparison",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    fig2.savefig(HEIGHT_MEMORY_PLOT_PATH, dpi=220)
    plt.close(fig2)


def main():
    """Run the full BST vs. AVL benchmark suite and save CSV and graph outputs.
    Prints environment details and live progress for each configuration.
    """
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    print(
        f"Environment: Python {platform.python_version()} | "
        f"{platform.system()} {platform.release()} ({platform.machine()}) | "
        f"Recursion limit: {sys.getrecursionlimit()}"
    )

    rows = []
    for workload in WORKLOADS:
        for size in INPUT_SIZES:
            for tree_cls in (BST, AVLTree):
                row = measure_configuration(tree_cls, workload, size)
                rows.append(row)
                print(
                    f"{row['tree_type']:3s} | {row['workload']:11s} | N={row['size']:4d} | "
                    f"trials={row['completed_trials']}/{row['planned_trials']} | "
                    f"ops={str(row['operation_count']):>5s} | "
                    f"median={str(row['median_ms']):>8s} ms | "
                    f"height={str(row['final_height']):>4s} | "
                    f"mem={str(row['peak_memory_kb']):>7s} KiB | "
                    f"{row['correctness']}"
                )

    write_csv(rows, CSV_PATH)
    generate_plots(rows)
    print(f"\nSaved CSV: {CSV_PATH}")
    print(f"Saved graphs: {RUNTIME_PLOT_PATH}, {HEIGHT_MEMORY_PLOT_PATH}")


if __name__ == "__main__":
    main()
