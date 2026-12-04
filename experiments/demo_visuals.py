"""Build the offline visual companion from the demo's actual results."""

from base64 import b64encode
import csv
from io import BytesIO
from math import dist
from pathlib import Path
from string import Template
from tempfile import NamedTemporaryFile

import numpy as np
from matplotlib.colors import BoundaryNorm
from matplotlib.ticker import StrMethodFormatter

from analysis.plots import STYLE, best_at, plt, style_axes
from benchmarks.functions import BENCHMARKS
from ga.operators import mutation_step
from ga.settings import SETTINGS


# Close-up windows show the features that distinguish the objectives.
# Each entry gives x limits, y limits, global minimum and contour levels.
LANDSCAPES = {
    "sphere": ((-4, 4), (-4, 4), (0, 0), np.linspace(0, 32, 17)),
    "rosenbrock": ((-2.4, 2.4), (-0.5, 4.3), (1, 1), np.r_[0, np.geomspace(0.1, 4_000, 18)]),
    "rastrigin": ((-3, 3), (-3, 3), (0, 0), np.linspace(0, 60, 16)),
    "ackley": ((-8, 8), (-8, 8), (0, 0), np.linspace(0, 20, 21)),
    "griewank": ((-20, 20), (-20, 20), (0, 0), np.linspace(0, 2.2, 23)),
}
FINISH_STYLES = {
    "ga": ("A", "o"),
    "ga_fixed": ("B", "s"),
    "hill_climber": ("C", "^"),
    "random_search": ("D", "P"),
}
TAKEAWAY_NAMES = {
    "ga": "Shrinking-step GA",
    "ga_fixed": "Fixed-step GA",
    "hill_climber": "Hill climber",
    "random_search": "Random search",
}
ORIGIN = (0, 0)
LANDSCAPE_CUES = {
    "sphere": ("Closer to the star means a lower score.",),
    "rosenbrock": ("Both points lie on the dashed valley floor, where the score is just (1 − x)². "
                   "(0, 0) scores 1. (1, 1) scores 0, the lowest possible score.",),
    "rastrigin": ("A dip can look good locally, with a deeper dip elsewhere.",),
    "ackley": ("A broad outer region surrounds a rippled basin at the centre.",),
    "griewank": ("Ripples create low-scoring dips away from the star.",),
}
SAVED_EXPLANATIONS = {
    "sphere": "Small steps can move a point closer to zero once it is near the bottom of the bowl.",
    "rosenbrock": "Small steps can improve a point while keeping it inside the narrow valley.",
    "rastrigin": "Small steps can refine a dip. Larger steps can reach another dip.",
    "ackley": "Small steps can refine a point inside the central basin.",
}


def png_url(data):
    return "data:image/png;base64," + b64encode(data).decode("ascii")


def cue_list(*items):
    return '<ul class="cue-list">' + "".join(f'<li>{item}</li>' for item in items) + '</ul>'


def figure_url(fig):
    with BytesIO() as buffer:
        fig.savefig(buffer, format="png", dpi=145, facecolor="white")
        plt.close(fig)
        return png_url(buffer.getvalue())


def landscape_image(name, finishes, *, zoom=False):
    x_bounds, y_bounds, minimum, levels = LANDSCAPES[name]
    if zoom:
        points = np.array([ORIGIN, minimum, *finishes.values()])
        centre = (points.min(axis=0) + points.max(axis=0)) / 2
        radius = max(np.ptp(points, axis=0).max() * 0.78, 1e-8)
        x_bounds = centre[0] - radius, centre[0] + radius
        y_bounds = centre[1] - radius, centre[1] + radius
    x = np.linspace(*x_bounds, 181)
    y = np.linspace(*y_bounds, 181)
    objective = BENCHMARKS[name]["fn"]
    z = np.array([[objective((x_value, y_value)) for x_value in x] for y_value in y])
    if zoom and name != "rosenbrock":
        levels = np.linspace(0, z.max(), 17)

    fig, ax = plt.subplots(figsize=(4.8, 3.8), layout="constrained")
    ax.contourf(x, y, z, levels=levels, cmap="viridis", norm=BoundaryNorm(levels, 256), extend="max")
    ax.contour(x, y, z, levels=levels[1:-1], colors="white", alpha=0.25, linewidths=0.5)
    if minimum != ORIGIN:
        ax.plot(x, x**2, color="white", linestyle="--", linewidth=1.1, alpha=0.8)
        ax.scatter(*ORIGIN, marker="D", s=45, color="white", edgecolor="#12263a", zorder=4)
    ax.scatter(*minimum, marker="*", s=135, color="white", edgecolor="#12263a", zorder=4)
    for method, point in finishes.items():
        _, marker = FINISH_STYLES[method]
        ax.scatter(*point, marker=marker, s=48, color=STYLE[method]["color"], edgecolor="#172a3d",
                   linewidth=0.8, zorder=5)
    if zoom:
        label_finishes(ax, finishes)
    ax.set(xlim=x_bounds, ylim=y_bounds, aspect="equal", xlabel="First input (x₁)", ylabel="Second input (x₂)")
    return figure_url(fig)


def label_finishes(ax, finishes):
    # Keep labels apart when actual points cluster. The lines end at the true coordinates.
    ordered = sorted(finishes, key=lambda method: finishes[method][0])
    for side, pair in zip((0.08, 0.92), (ordered[:2], ordered[2:])):
        for height, method in zip((0.1, 0.9), sorted(pair, key=lambda item: finishes[item][1])):
            label, _ = FINISH_STYLES[method]
            colour = STYLE[method]["color"]
            ax.annotate(label, finishes[method], xytext=(side, height), textcoords="axes fraction",
                        ha="center", va="center", weight="bold", zorder=6,
                        bbox={"boxstyle": "round,pad=0.28", "facecolor": "white", "edgecolor": colour},
                        arrowprops={"arrowstyle": "-", "color": "white", "linewidth": 1.15})


def finishes_table(name, methods, finishes):
    minimum = LANDSCAPES[name][2]
    minimum_column = f'<th scope="col">Distance to {minimum}</th>' if minimum != ORIGIN else ""
    rows = []
    for method, label in methods.items():
        point, score = finishes[name, method]
        letter, _ = FINISH_STYLES[method]
        x, y = point
        distance_cell = f"<td>{dist(point, minimum):.4g}</td>" if minimum != ORIGIN else ""
        rows.append(f'<tr><th scope="row"><b>{letter}</b> {label}</th>'
                    f'<td>({x:.4g}, {y:.4g})</td><td>{dist(point, ORIGIN):.4g}</td>'
                    f'{distance_cell}<td>{score:.4g}</td></tr>')
    return f'''
    <table aria-label="{name.title()} two-variable finish positions">
      <thead><tr><th scope="col">Method</th><th scope="col">Best point (x, y)</th>
        <th scope="col">Distance to (0, 0)</th>{minimum_column}<th scope="col">Score</th></tr></thead>
      <tbody>{"".join(rows)}</tbody>
    </table>'''


def live_image(name, methods, histories):
    fig, ax = plt.subplots(figsize=(6.4, 4.0), layout="constrained")
    style_axes(ax)
    for method in methods:
        history = histories[name, method]
        ax.step(history["evals"], history["best"], where="post", linewidth=2.3, **STYLE[method])

    positive = all(min(histories[name, method]["best"]) > 0 for method in methods)
    ax.set(xlim=(0, max(histories[name, method]["evals"][-1] for method in methods)),
           xlabel="Objective calls", ylabel="Best fitness so far (log)" if positive else "Best fitness so far",
           yscale="log" if positive else "linear")
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.legend(loc="upper right", framealpha=0.95)
    return figure_url(fig)


def score_table(name, methods, histories, medians):
    live = {method: histories[name, method]["best"][-1] for method in methods}
    saved = {method: medians[name, method] for method in methods}
    rows = []
    for method, label in methods.items():
        cells = []
        for scores in (live, saved):
            value = scores[method]
            score = f"{value:.5g}"
            cells.append(f"<td><strong>{score}</strong></td>" if value == min(scores.values()) else f"<td>{score}</td>")
        rows.append(f'<tr><th scope="row">{label}</th>{"".join(cells)}</tr>')
    return "".join(rows)


def key_takeaway(*items):
    return '<aside class="key-takeaway"><h3>Key takeaway</h3>' + cue_list(*items) + '</aside>'


def score_parts(name, point, score):
    """Use the recorded score and one objective term to explain a two-part score."""
    if name == "rosenbrock":
        away_from_one = float(np.sum((point[:-1] - 1) ** 2))
        return {"penalty for missing the valley": score - away_from_one,
                "penalty for being away from 1": away_from_one}
    squared_distance = float(np.sum(point ** 2))
    distance_penalty = squared_distance
    if name == "ackley":
        distance_penalty = float(-20 * np.expm1(-0.2 * np.sqrt(squared_distance / point.size)))
    elif name == "griewank":
        distance_penalty = squared_distance / 4000
    return {"distance penalty": distance_penalty, "ripple penalty": score - distance_penalty}


def explain_best_point(name, winner, runner_up, finishes):
    best_point, best_score = finishes[name, winner]
    next_point, next_score = finishes[name, runner_up]
    first, second = TAKEAWAY_NAMES[winner], TAKEAWAY_NAMES[runner_up]
    if best_score == next_score:
        return f"{first} and {second} found points with the same score."
    if name == "sphere":
        return (f"Sphere squares the distance to zero. {first} got {np.linalg.norm(best_point):.3g} away, "
                f"versus {np.linalg.norm(next_point):.3g} for {second}.")

    best_parts = score_parts(name, best_point, best_score)
    next_parts = score_parts(name, next_point, next_score)
    main_difference = max(best_parts, key=lambda part: next_parts[part] - best_parts[part])
    other_part = next(part for part in best_parts if part != main_difference)
    explanation = (f"{first} had a smaller {main_difference} "
                   f"({best_parts[main_difference]:.3g} vs {next_parts[main_difference]:.3g} for {second}).")
    if best_parts[other_part] > next_parts[other_part]:
        return explanation + f" That gain outweighed its higher {other_part}."
    return explanation


def finish_takeaway(name, methods, finishes):
    winner, runner_up, *_ = sorted(methods, key=lambda method: finishes[name, method][1])
    reason = explain_best_point(name, winner, runner_up, finishes)
    if name == "griewank":
        return key_takeaway(reason, "The zoom shows good dips away from the star.")
    return key_takeaway(reason)


def live_takeaway(name, methods, histories, finishes):
    winner, runner_up, *_ = sorted(methods, key=lambda method: finishes[name, method][1])
    reason = explain_best_point(name, winner, runner_up, finishes)
    if winner != "ga":
        return key_takeaway(reason)
    history = histories[name, winner]
    halfway = history["evals"][-1] // 2
    middle_score = best_at(history, np.array([halfway]))[0]
    fixed_middle_score = best_at(histories[name, "ga_fixed"], np.array([halfway]))[0]
    if fixed_middle_score < middle_score:
        return key_takeaway(reason, "Fixed-step GA led at halfway. The shrinking-step GA passed it as its mutations got smaller.")
    final = finishes[name, winner][1]
    if final < middle_score:
        return key_takeaway(reason, f"As mutations got smaller, the score dropped from {middle_score:.3g} at halfway to {final:.3g}.")
    return key_takeaway(reason)


def saved_takeaway(name, pair):
    notes = []
    if name == "griewank":
        budget = int(pair["max_evals"]) if pair else 300_000
        late = budget * 99 // 100
        bounds = BENCHMARKS[name]
        span = bounds["upper"] - bounds["lower"]
        small_step = mutation_step(SETTINGS, late, budget) * span
        fixed_step = SETTINGS["mutation_step"] * span
        notes.append("The curves stay close until about 250,000 calls. Small late moves can fine-tune a good dip.")
        notes.append(f"At {late:,} calls, mutation spread was {small_step:.3g} units for shrinking-step and {fixed_step:g} for fixed-step.")
    else:
        notes.append(SAVED_EXPLANATIONS[name])
    if pair:
        wins = f"Shrinking won {pair['wins']}/{pair['pairs']} matched runs against fixed-step."
        p = float(pair["p_holm"])
        if p >= 0.05:
            wins += f" Holm p {p:.3g} is inconclusive."
        if name == "griewank":
            notes[-1] += " " + wins
        else:
            notes.append(wins)
    return key_takeaway(*notes)


def write_demo_page(path, problems, methods, histories, medians, saved_plots, finishes, live_finishes, assessment):
    template = Template(Path(__file__).with_suffix(".html").read_text(encoding="utf-8"))
    paired_path = path.with_name("paired.csv")
    pairs = {}
    if paired_path.is_file():
        with paired_path.open(newline="", encoding="utf-8") as file:
            pairs = {row["function"]: row for row in csv.DictReader(file)
                     if row["family"] == "ablation" and row["dim"] == "30"
                     and row["method"] == "ga" and row["reference"] == "ga_fixed"}
    buttons = []
    panels = []
    for index, (name, description) in enumerate(problems.items()):
        title = name.title()
        minimum = LANDSCAPES[name][2]
        points = {method: finishes[name, method][0] for method in methods}
        objective = BENCHMARKS[name]["fn"]
        landscape_key = f'★ Global minimum {minimum} scores {objective(minimum):g}'
        if minimum != ORIGIN:
            landscape_key += (f' <span>◆ {ORIGIN} scores {objective(ORIGIN):g}</span>'
                              ' <span>Dashed line is the valley floor y = x²</span>')
        buttons.append(f'<button type="button" data-benchmark="{name}" aria-controls="{name}" '
                       f'aria-pressed="{str(index == 0).lower()}">{title}</button>')
        panels.append(f'''
        <section id="{name}" aria-label="{title}" {"hidden" if index else ""}>
          <div class="charts">
            <article class="card">
              <h2>{title} · {description}</h2>
              <p>Close-up · darker means a lower score.</p>
              <img src="{landscape_image(name, points)}" alt="{title} contours with the four methods’ best points and a star at the global minimum">
              <p class="map-key">{landscape_key}</p>
              {cue_list(*LANDSCAPE_CUES[name])}
            </article>
            <article class="card">
              <div data-view="endpoints">
                <h2>Where the methods finished</h2>
                <p>Two variables · seed 0 · 10,000 calls per method</p>
                <img src="{landscape_image(name, points, zoom=True)}" alt="Close-up of the four best points, labelled A to D. Exact positions are in the table below.">
                <p class="map-key">A–D mark the best point each method found.</p>
                {finish_takeaway(name, methods, finishes)}
              </div>
              <div data-view="live" hidden>
                <h2>How the four methods improve</h2>
                <p>Live run · 10 dimensions · seed 0 · 10,000 calls per method</p>
                <img src="{live_image(name, methods, histories)}" alt="{title} live best-fitness curves for all four methods">
                {live_takeaway(name, methods, histories, live_finishes)}
              </div>
              <div data-view="saved" hidden>
                <h2>How the four methods improve</h2>
                <p>Saved study · 30 dimensions · 30 runs · 300,000 calls per method</p>
                <img src="{png_url(saved_plots[name].read_bytes())}" alt="{title} median best-fitness curves across 30 runs, with the middle half shaded">
                <p class="map-key">Line = median · Shading = middle half · Adaptive = shrinking step</p>
                {saved_takeaway(name, pairs.get(name))}
              </div>
            </article>
          </div>
          <article class="card scores" data-view="endpoints">
            <h2>Best points found in 2D <small>Distances are straight-line. Lower score is better.</small></h2>
            <div class="table-scroll">{finishes_table(name, methods, finishes)}</div>
          </article>
          <article class="card scores" data-comparison-scores hidden>
            <h2>Best fitness at the end <small>Lower is better</small></h2>
            <table aria-label="{title} final scores">
              <thead><tr><th scope="col">Method</th><th scope="col">Live run</th><th scope="col">Saved median</th></tr></thead>
              <tbody>{score_table(name, methods, histories, medians)}</tbody>
            </table>
          </article>
        </section>''')

    html = template.substitute(buttons="\n".join(buttons), panels="\n".join(panels), **assessment)
    temporary_path = None
    try:
        # A file in the output folder inherits its permissions on Windows.
        with NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False) as file:
            temporary_path = Path(file.name)
            file.write(html)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
