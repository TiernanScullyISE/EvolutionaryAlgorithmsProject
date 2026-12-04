"""Render the demo's saved paired and sensitivity results."""

import numpy as np
import pandas as pd

from analysis.plots import plt, style_axes
from analysis.stats import load_runs
from benchmarks.functions import BENCHMARKS
from experiments.demo_visuals import cue_list, figure_url
from experiments.runner import YAO_BUDGETS
from experiments.sensitivity import BUDGET, DIMENSION, FUNCTIONS, SEEDS, STEPS
from ga.settings import SETTINGS


CHALLENGES = {
    "sphere": "One smooth bowl",
    "rosenbrock": "A narrow, curved valley",
    "rastrigin": "Many repeating dips",
    "ackley": "A rippled basin with a broad outer region",
    "griewank": "A shallow bowl with interacting ripples",
}

# Yao, Liu and Lin (1999), Tables II–III: row ID, FEP (mean, SD), CEP (mean, SD).
YAO_PUBLISHED = {
    "sphere": ("II · f1", (0.00057, 0.00013), (0.00022, 0.00059)),
    "rosenbrock": ("II · f5", (5.06, 5.87), (6.17, 13.61)),
    "rastrigin": ("III · f9", (0.046, 0.012), (89.0, 23.1)),
    "ackley": ("III · f10", (0.018, 0.0021), (9.2, 2.8)),
    "griewank": ("III · f11", (0.016, 0.022), (0.086, 0.12)),
}


def pair_chart(group, methods):
    rows = []
    for row in group.itertuples():
        reference = "Fixed-step GA" if row.reference == "ga_fixed" else methods[row.reference]
        counts = (("wins", row.wins), ("ties", row.ties), ("losses", row.losses))
        segments = "".join(f'<span class="{kind}" style="flex-grow:{count}"></span>'
                           for kind, count in counts if count)
        description = " · ".join(f"{count} {kind}" for kind, count in counts if count)
        outcome = "Evidence of a difference" if row.p_holm < 0.05 else "Inconclusive"
        rows.append(f'''
          <li class="pair-outcome">
            <div class="pair-label"><strong>vs {reference}</strong><span>{description}</span></div>
            <div class="pair-bar" aria-hidden="true">{segments}</div>
            <div class="pair-test"><span>Raw p {row.p_value:.3g} · Holm p {row.p_holm:.3g}</span><strong>{outcome}</strong></div>
          </li>''')
    total = int(group["pairs"].max())
    return f'''
    <figure class="paired-chart">
      <figcaption><strong>Shrinking-step GA vs each reference</strong>
        <span class="pair-legend"><span class="wins">Win</span><span class="ties">Tie</span><span class="losses">Loss</span></span>
      </figcaption>
      <div class="pair-axis" aria-hidden="true"><span>0</span><span>{total // 3}</span>
        <span>{2 * total // 3}</span><span>{total} seeds</span></div>
      <ul class="pair-outcomes">{"".join(rows)}</ul>
    </figure>'''


def seed_example(runs, name, dim, budget):
    group = runs[(runs["function"] == name) & (runs["dim"] == dim) & (runs["max_evals"] == budget)]
    # Use the first seed with both variants rather than choosing an example that favours either.
    scores = group.pivot(index="seed", columns="algorithm", values="best_fitness")
    seed = scores[["ga", "ga_fixed"]].dropna().index[0]
    shrinking, fixed = scores.loc[seed, ["ga", "ga_fixed"]]
    outcome = "Shrinking wins" if shrinking < fixed else "Fixed wins" if shrinking > fixed else "Tie"
    return (f'<p class="chart-cue"><strong>Example, seed {seed}.</strong> Shrinking {shrinking:.4g} · '
            f'Fixed {fixed:.4g} · {outcome}.</p>')


def paired_panels(main_folder, methods):
    source = main_folder / "paired.csv"
    if not source.is_file():
        return '<p class="chart-cue">Saved main paired results are unavailable. Expected results/main/paired.csv.</p>'
    pairs = pd.read_csv(source)
    runs = load_runs(main_folder / "runs.csv")
    baseline = pairs[pairs["family"] == "baseline"]
    ablation = pairs[pairs["family"] == "ablation"]
    baseline_sweeps = int((baseline["wins"] == baseline["pairs"]).sum())
    ablation_wins = int(((ablation["median_difference"] < 0) & (ablation["p_holm"] < 0.05)).sum())
    hits = int(runs["success"].sum())
    overview = (f'<p class="study-meta">{len(runs):,} runs · 5 benchmarks · 30 seeds per setting · '
                f'{hits:,} runs hit the 10⁻⁸ target</p>')
    answer = "It depended on the comparison."
    if len(baseline) and baseline_sweeps == len(baseline):
        answer = "Yes against both baselines."
        if ablation_wins > len(ablation) / 2:
            answer += " Mostly against fixed-step."
    exceptions = "".join(
        f'<li><strong>{row.function.title()}, {row.dim}D.</strong> Shrinking won {row.wins}/{row.pairs} pairs '
        f'against fixed-step. Holm p {row.p_holm:.3g} was inconclusive.</li>'
        for row in ablation[ablation["p_holm"] >= 0.05].itertuples()
    )
    summary = f'''
    <section class="takeaways">
      <h3>{answer}</h3>
      <ul>
        <li><strong>Baselines.</strong> Shrinking beat random search and hill climbing on every seed in
          {baseline_sweeps}/{len(baseline)} comparisons.</li>
        <li><strong>Fixed-step GA.</strong> There was evidence of lower scores with shrinking in
          {ablation_wins}/{len(ablation)} comparisons.</li>
        {exceptions}
      </ul>
    </section>'''
    options = "".join(f'<button type="button" data-pair-filter="function" value="{name}" '
                      f'aria-pressed="{str(name == "rastrigin").lower()}">{name.title()}</button>'
                      for name in BENCHMARKS)
    controls = f'''
    <div class="controls pair-filters">
      <div role="group" aria-label="Paired benchmark">{options}</div>
      <div role="group" aria-label="Paired dimensions">
        <button type="button" value="10" data-pair-filter="dimension" aria-pressed="false">10D</button>
        <button type="button" value="30" data-pair-filter="dimension" aria-pressed="true">30D</button>
      </div>
    </div>'''
    panels = []
    for (name, dim, budget), group in pairs.groupby(["function", "dim", "max_evals"]):
        problem = BENCHMARKS[name]
        minimum = "all ones" if name == "rosenbrock" else "all zeros"
        state = "" if (name, dim) == ("rastrigin", 30) else "hidden"
        panels.append(f'''
        <div data-pair-function="{name}" data-pair-dim="{dim}" {state}>
          <h3>{name.title()}, {dim}D · {budget:,} calls per run</h3>
          <p class="study-meta">{CHALLENGES[name]} · [{problem['lower']:g}, {problem['upper']:g}] per input · Zero at {minimum}</p>
          {pair_chart(group, methods)}
          {seed_example(runs, name, dim, budget)}
        </div>''')
    return overview + controls + "\n".join(panels) + summary


def sensitivity_image(runs, name):
    fig, ax = plt.subplots(figsize=(3.9, 2.45), layout="constrained")
    style_axes(ax)
    scores = [runs.loc[(runs["function"] == name) & (runs["initial_step_fraction"] == step), "best_fitness"]
              for step in STEPS]
    for index, (values, colour) in enumerate(zip(scores, ("#3876b8", "#118168", "#b95823")), start=1):
        positions = index + np.linspace(-0.2, 0.2, len(values))
        ax.scatter(positions, values, s=22, color=colour, alpha=0.8, zorder=3)
        ax.hlines(np.median(values), index - 0.28, index + 0.28, color="#12263a", linewidth=2.2, zorder=4)
    positive = all(np.min(values) > 0 for values in scores)
    ax.set(title=name.title(), ylabel="Best score (log)" if positive else "Best score",
           yscale="log" if positive else "linear")
    ax.tick_params(labelsize=11)
    ax.yaxis.label.set_size(11)
    ax.title.set_size(14)
    ax.set_xticks(range(1, len(STEPS) + 1), [f"{step:.0%}" for step in STEPS])
    return figure_url(fig)


def sensitivity_panel(folder):
    raw, paired = folder / "runs.csv", folder / "paired.csv"
    if not raw.is_file() or not paired.is_file():
        return '<p class="chart-cue">Saved sensitivity evidence is unavailable. Expected runs.csv and paired.csv in results/sensitivity.</p>'
    runs = load_runs(raw)
    pairs = pd.read_csv(paired)
    recorded = set(runs["function"])
    available = [name for name in FUNCTIONS if name in recorded]
    step_labels = {f"ga_step_{step:.2f}": f"{step:.0%}" for step in STEPS}
    rows = []
    findings = {}
    for name in available:
        cells = []
        comparison_notes = []
        comparisons = pairs[pairs["function"] == name].sort_values("method")
        for row in comparisons.itertuples():
            step = step_labels[row.method]
            reference = step_labels[row.reference]
            supported = row.p_holm < 0.05
            outcome = "Difference supported" if supported else "Inconclusive"
            cells.append(f'<td>{row.wins}/{row.pairs} wins · Holm p {row.p_holm:.3g}<br><span>{outcome}</span></td>')
            if not supported:
                comparison_notes.append(f"{step} vs {reference} was inconclusive.")
            elif row.median_difference < 0:
                comparison_notes.append(f"{step} beat {reference} in {row.wins}/{row.pairs} pairs.")
            else:
                comparison_notes.append(f"{step} lost to {reference} in {row.losses}/{row.pairs} pairs.")
        rows.append(f'<tr><th scope="row">{name.title()}</th>{"".join(cells)}</tr>')
        if (comparisons["p_holm"] >= 0.05).all():
            comparison_notes = ["Both comparisons with 10% were inconclusive."]
        findings[name] = " ".join(comparison_notes)
    answer = "Yes. Changing the starting step mattered in this study."
    if not (pairs["p_holm"] < 0.05).any():
        answer = "The comparisons were inconclusive."
    selection_buttons = {
        "all": "All five" if len(available) == 5 else "All benchmarks",
        **{name: name.title() for name in available},
    }
    buttons = "".join(f'<button type="button" data-sensitivity-target="{name}" aria-controls="sensitivity-charts sensitivity-takeaways" '
                      f'aria-pressed="{str(name == "all").lower()}">{label}</button>'
                      for name, label in selection_buttons.items())
    plots = "".join(f'<figure data-sensitivity-chart="{name}"><img class="sensitivity-plot" src="{sensitivity_image(runs, name)}" '
                     f'alt="{name.title()} final scores at 5%, 10% and 20% starting steps. Each dot is one run."></figure>'
                     for name in available)
    supported = pairs[(pairs["method"] == "ga_step_0.05") & (pairs["p_holm"] < 0.05)]
    better = ", ".join(name.title() for name in available
                       if ((supported["function"] == name) & (supported["median_difference"] < 0)).any())
    worse = ", ".join(name.title() for name in available
                      if ((supported["function"] == name) & (supported["median_difference"] > 0)).any())
    overview = " ".join(note for note in (f"5% beat 10% on {better}." if better else "",
                                           f"10% beat 5% on {worse}." if worse else "") if note)
    notes = "".join(f'<li data-sensitivity-note="{name}" hidden><strong>{name.title()}.</strong> {finding}</li>'
                    for name, finding in findings.items())
    return f'''
    <p class="study-meta">{len(runs):,} runs · {len(available)} benchmarks · {DIMENSION}D · seeds {SEEDS.start}–{SEEDS.stop - 1} ·
      {BUDGET:,} calls per run · {len(pairs)} comparisons</p>
    <div class="controls pair-filters">
      <div role="group" aria-label="Sensitivity benchmark">{buttons}</div>
    </div>
    <div id="sensitivity-charts" class="sensitivity-charts" data-selection="all">{plots}</div>
    <p class="map-key">Starting step across the bottom · Dot = one run · Line = median · Lower is better</p>
    <section class="takeaways" id="sensitivity-takeaways">
      <h3>{answer}</h3>
      <ul>
        <li data-sensitivity-note="all">{overview or "See the paired results below for each benchmark."}</li>
        {notes}
      </ul>
    </section>
    <div class="table-scroll">
      <table class="sensitivity-table" aria-label="Paired comparisons of starting mutation steps, with Holm-adjusted p-values">
        <thead><tr><th scope="col">Benchmark</th><th scope="col">5% vs 10%</th><th scope="col">20% vs 10%</th></tr></thead>
        <tbody>{"".join(rows)}</tbody>
      </table>
    </div>'''


def literature_image(local):
    fig, ax = plt.subplots(figsize=(10.4, 3.0), layout="constrained")
    style_axes(ax)
    names = list(YAO_PUBLISHED)
    positions = np.arange(len(names))
    ax.scatter(local.loc[names, "mean"], positions - 0.22, color="#257de0", s=55, label="Our GA")
    ax.scatter([YAO_PUBLISHED[name][1][0] for name in names], positions, marker="^",
               color="#118168", s=60, label="Fast EP")
    ax.scatter([YAO_PUBLISHED[name][2][0] for name in names], positions + 0.22, marker="s",
               color="#b95823", s=46, label="Classical EP")
    scale = "log" if local["mean"].min() > 0 else "linear"
    ax.set(xscale=scale, ylim=(len(names) - 0.5, -0.5),
           xlabel=f"Mean final best score ({scale} scale) · lower is better")
    ax.set_yticks(positions, [name.title() for name in names])
    ax.tick_params(labelsize=12)
    ax.xaxis.label.set_size(12)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), frameon=False, ncol=3, fontsize=12)
    return figure_url(fig)


def literature_panel(folder):
    raw = folder / "runs.csv"
    if not raw.is_file():
        return '<p class="chart-cue">Saved literature comparison unavailable. Expected results/yao/runs.csv.</p>'
    runs = load_runs(raw)
    ga_runs = runs[runs["algorithm"] == "ga"]
    budgets = ga_runs["function"].map(YAO_BUDGETS)
    if (set(ga_runs["function"]) != set(YAO_PUBLISHED) or not (ga_runs["dim"] == 30).all()
            or not (ga_runs["evaluations"] == budgets).all() or not (ga_runs["max_evals"] == budgets).all()):
        return '<p class="chart-cue">The saved GA runs need all five functions at 30D and the published call budgets.</p>'

    local = ga_runs.groupby("function")["best_fitness"].agg(["mean", "std", "count"])
    counts = sorted(set(local["count"]))
    local_counts = str(counts[0]) if len(counts) == 1 else f"{counts[0]}–{counts[-1]}"
    fep_lower = sum(fep[0] < local.at[name, "mean"] for name, (_, fep, _) in YAO_PUBLISHED.items())
    ga_lower = [name.title() for name, (_, _, cep) in YAO_PUBLISHED.items() if local.at[name, "mean"] < cep[0]]
    if ga_lower:
        better_on = " and ".join(filter(None, (", ".join(ga_lower[:-1]), ga_lower[-1])))
        cep_comparison = f"Our GA had a lower mean than classical EP on {better_on}."
    else:
        cep_comparison = ""
    rows = []
    for name, (identifier, fep, cep) in YAO_PUBLISHED.items():
        problem = BENCHMARKS[name]
        rows.append(f'<tr><th scope="row">{name.title()} <small>{identifier}</small></th>'
                    f'<td>[{problem["lower"]:g}, {problem["upper"]:g}]</td><td>{YAO_BUDGETS[name]:,}</td>'
                    f'<td>{local.at[name, "mean"]:.3g} ± {local.at[name, "std"]:.3g}</td>'
                    f'<td>{fep[0]:g} ± {fep[1]:g}</td><td>{cep[0]:g} ± {cep[1]:g}</td></tr>')
    return f'''
    <p class="study-meta">Five matched objectives · 30 dimensions · same uniform starting ranges · matched calls</p>
    <p>{local_counts} local GA runs and 50 published runs per method on each benchmark.</p>
    <img src="{literature_image(local)}" alt="Mean final best scores for the project GA and the paper’s fast and classical EP on five matched benchmarks.">
    <details class="exact-results">
      <summary>Exact scores, starting ranges and call budgets</summary>
      <p>Scores are shown as mean ± standard deviation across runs.</p>
      <div class="table-scroll">
        <table aria-label="Yao published scores and matched local results">
          <thead><tr><th scope="col">Benchmark and paper row</th><th scope="col">Starting range</th>
            <th scope="col">Calls per run</th><th scope="col">Our GA</th><th scope="col">Fast EP</th>
            <th scope="col">Classical EP</th></tr></thead>
          <tbody>{"".join(rows)}</tbody>
        </table>
      </div>
    </details>
    <section class="takeaways">
      <h3>Results and what we’d try next</h3>
      <ul>
        <li><strong>Overall.</strong> Fast EP reported a lower mean than our GA on {fep_lower}/{len(YAO_PUBLISHED)} benchmarks.</li>
        {f'<li>{cep_comparison}</li>' if cep_comparison else ''}
        <li><strong>Rastrigin at 500,100 calls.</strong> Fast EP {YAO_PUBLISHED['rastrigin'][1][0]:g} ·
          Our GA {local.at['rastrigin', 'mean']:.3g} · Classical EP {YAO_PUBLISHED['rastrigin'][2][0]:g}.</li>
        <li><strong>What might explain it.</strong> Big jumps can help Fast EP escape dips on Rastrigin and Ackley.
          Our GA’s shrinking steps help it fine-tune. On the smooth Sphere benchmark, Classical EP scored lower than Fast EP.</li>
        <li><strong>Next test.</strong> Give our GA occasional Cauchy jumps early and keep small Gaussian steps later.
          Compare it with our current GA using the same seeds and call budgets.</li>
      </ul>
    </section>'''


def assessment_sections(main_folder, methods):
    return {
        "paired_evidence": paired_panels(main_folder, methods),
        "sensitivity_evidence": sensitivity_panel(main_folder.parent / "sensitivity"),
        "sensitivity_final_step": f"{SETTINGS['final_mutation_step']:.2%}",
        "mutation_probability": f"{SETTINGS['mutation_rate']:.0%}",
        "literature_evidence": literature_panel(main_folder.parent / "yao"),
    }
