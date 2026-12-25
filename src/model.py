#!/usr/bin/env python3
"""Partridge in a pear tree model.

Three estimands are kept separate throughout:
  1. Natural occurrence: probability that a wild partridge, sampled at a
     random instant, is perched in a pear tree.  Computed by species as
     (fraction of time in any tree) x (pear share of perchable trees).
     The pear share is anchored by a global tree count calculation and
     then assumed for farmland, because partridges do not sample the
     global forest at random.  Perch time budgets are guesses translated
     from qualitative behaviour reports and are labelled as such.
  2. Being given one: a deliberate procurement chain, plus an
     unconditional version that multiplies by a guessed attempt rate.
  3. The full twelve days list: exact gift counts and costs from the
     published 2026 price index item prices, plus a joint procurement
     probability over every gift unit, delivery day, and, in the literal
     version, every in-tree presentation.
"""
import csv, json, math, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(20261225)

inp = {}
with open(os.path.join(ROOT, "data/inputs.csv")) as fh:
    for row in csv.DictReader(fh):
        inp[row["name"]] = {k: (float(row[k]) if k in ("value", "low", "high") else row[k])
                            for k in row}
def v(name): return inp[name]["value"]

gifts = []
with open(os.path.join(ROOT, "data/gift_prices.csv")) as fh:
    for row in csv.DictReader(fh):
        gifts.append(dict(k=int(row["k"]), gift=row["gift"],
                          price=float(row["price_set_usd"]), category=row["category"]))

R = {}          # raw numeric summary
P = {}          # placeholders for prose (preformatted strings or numbers)

def sig(x, digits=2):
    """Two significant figures, plain notation where readable."""
    if x == 0: return "0"
    if digits==1 and abs(x)>=10:
        return f"{round(x,-(int(math.floor(math.log10(abs(x)))))):,.0f}"
    if abs(x) >= 100:
        r = round(x, -(int(math.floor(math.log10(abs(x)))) - 1))
        return f"{r:,.0f}"
    if abs(x) < 0.001:
        return f"{x:.{digits-1}e}".replace("e-0", "e-").replace("e+0", "e")
    return f"{x:.{digits}g}"

def pct1(frac):
    """One significant figure percent for products of guessed inputs."""
    return sig(100*frac,1)+r"\%"
def pct(frac):
    """Probability fraction as a percent string at two significant figures,
    keeping extra digits only where rounding to 100 would erase the point."""
    x = 100 * frac
    if 99 < x < 100:
        return f"{x:.4g}" + r"\%"
    return sig(x) + r"\%"

def money(x):
    return f"{x:,.2f}"

def put(key, raw, formatted=None):
    R[key] = raw
    P[key] = formatted if formatted is not None else raw

# ---------------------------------------------------------------- pear trees
pear_trees = v("pear_area_ha") * v("pear_density_per_ha")
global_pear_share = pear_trees / v("global_trees")
pear_yield = v("pear_production_t") / v("pear_area_ha")
put("pear_area_mha", v("pear_area_ha") / 1e6, sig(v("pear_area_ha") / 1e6))
put("pear_density", v("pear_density_per_ha"), f"{v('pear_density_per_ha'):,.0f}")
put("pear_density_low", inp["pear_density_per_ha"]["low"], sig(inp["pear_density_per_ha"]["low"]))
put("pear_density_high", inp["pear_density_per_ha"]["high"], sig(inp["pear_density_per_ha"]["high"]))
put("pear_trees_million", pear_trees / 1e6, f"{pear_trees/1e6:,.0f}")
put("global_trees_trillion", v("global_trees") / 1e12, sig(v("global_trees") / 1e12))
put("global_pear_share_pct", 100 * global_pear_share, pct(global_pear_share))
put("global_pear_one_in", 1 / global_pear_share, sig(1 / global_pear_share))
put("pear_production_mt", v("pear_production_t") / 1e6, sig(v("pear_production_t") / 1e6))
put("pear_yield_t_ha", pear_yield, sig(pear_yield))
share_prevalence = pear_trees / (v("agricultural_land_ha") * v("farmland_tree_density_per_ha"))
share_low = pear_trees / (v("agricultural_land_ha") * inp["farmland_tree_density_per_ha"]["high"])
share_high = pear_trees / (v("agricultural_land_ha") * inp["farmland_tree_density_per_ha"]["low"])
put("ag_land_bha", v("agricultural_land_ha")/1e9, sig(v("agricultural_land_ha")/1e9))
put("farmland_density", v("farmland_tree_density_per_ha"), sig(v("farmland_tree_density_per_ha")))
put("farmland_density_low", inp["farmland_tree_density_per_ha"]["low"], sig(inp["farmland_tree_density_per_ha"]["low"]))
put("farmland_density_high", inp["farmland_tree_density_per_ha"]["high"], sig(inp["farmland_tree_density_per_ha"]["high"]))
put("farmland_pear_share_pct", 100*share_prevalence, pct(share_prevalence))
put("farmland_pear_share_low_pct", 100*share_low, pct(share_low))
put("farmland_pear_share_high_pct", 100*share_high, pct(share_high))
put("farmland_pear_one_in", 1/share_prevalence, sig(1/share_prevalence))
put("farmland_vs_global", share_prevalence/global_pear_share, sig(share_prevalence/global_pear_share))
put("share_vs_old_anchor", share_prevalence/0.001, sig(share_prevalence/0.001))
put("pref_low", inp["pear_preference_multiplier"]["low"], sig(inp["pear_preference_multiplier"]["low"]))
put("pref_high", inp["pear_preference_multiplier"]["high"], sig(inp["pear_preference_multiplier"]["high"]))
put("orchard_pear_share_pct", 100 * v("orchard_pear_share"), pct(v("orchard_pear_share")))

# ------------------------------------------------------------- estimand 1
grey_tree_frac = v("grey_tree_minutes_per_week") / (7 * 24 * 60)
red_tree_frac = v("red_tree_minutes_per_day") / (24 * 60)
share = pear_trees / (v("agricultural_land_ha") * v("farmland_tree_density_per_ha")) * v("pear_preference_multiplier")
p_grey = grey_tree_frac * share
p_red = red_tree_frac * share
p_arboreal = v("arboreal_tree_fraction") * share
minutes_year = 365 * 24 * 60

put("grey_tree_minutes_week", v("grey_tree_minutes_per_week"), sig(v("grey_tree_minutes_per_week")))
put("grey_tree_minutes_low", inp["grey_tree_minutes_per_week"]["low"], sig(inp["grey_tree_minutes_per_week"]["low"]))
put("grey_tree_minutes_high", inp["grey_tree_minutes_per_week"]["high"], sig(inp["grey_tree_minutes_per_week"]["high"]))
put("red_tree_minutes_day", v("red_tree_minutes_per_day"), sig(v("red_tree_minutes_per_day")))
put("red_tree_minutes_low", inp["red_tree_minutes_per_day"]["low"], sig(inp["red_tree_minutes_per_day"]["low"]))
put("red_tree_minutes_high", inp["red_tree_minutes_per_day"]["high"], sig(inp["red_tree_minutes_per_day"]["high"]))
put("grey_any_tree_pct", 100 * grey_tree_frac, pct(grey_tree_frac))
put("red_any_tree_pct", 100 * red_tree_frac, pct(red_tree_frac))
put("grey_ground_pct", 100 * (1 - grey_tree_frac), r"99.99\%")
put("red_ground_pct", 100 * (1 - red_tree_frac), sig(100 * (1 - red_tree_frac)) + r"\%")
put("p_grey_pct", 100 * p_grey, pct1(p_grey))
put("p_red_pct", 100 * p_red, pct1(p_red))
put("p_grey_one_in", 1 / p_grey, sig(1 / p_grey))
put("p_red_one_in", 1 / p_red, sig(1 / p_red))
put("grey_minutes_year", p_grey * minutes_year, sig(p_grey * minutes_year))
put("red_minutes_year", p_red * minutes_year, sig(p_red * minutes_year))
put("grey_seconds_year", p_grey * minutes_year * 60, sig(p_grey * minutes_year * 60))
put("red_vs_grey", p_red / p_grey, sig(p_red / p_grey))
put("arboreal_tree_pct", 100 * v("arboreal_tree_fraction"), pct(v("arboreal_tree_fraction")))
put("p_arboreal_pct", 100 * p_arboreal, pct1(p_arboreal))
put("arboreal_vs_red", p_arboreal / p_red, sig(p_arboreal / p_red))
# orchard scenario and global-share scenario
put("p_grey_orchard_pct", 100 * grey_tree_frac * v("orchard_pear_share"),
    pct(grey_tree_frac * v("orchard_pear_share")))
put("p_red_orchard_pct", 100 * red_tree_frac * v("orchard_pear_share"),
    pct(red_tree_frac * v("orchard_pear_share")))
put("p_grey_global_pct", 100 * grey_tree_frac * global_pear_share,
    pct(grey_tree_frac * global_pear_share))
put("p_red_global_pct", 100 * red_tree_frac * global_pear_share,
    pct(red_tree_frac * global_pear_share))
# covey at-least-one at a random instant (independence, stated as a bound-like
# approximation; covey members in fact move together, so this is generous)
for sp, p, nname in (("grey", p_grey, "grey_covey_size"), ("red", p_red, "red_covey_size")):
    n = v(nname)
    p_any = 1 - (1 - p) ** n
    put(f"{sp}_covey_size", n, sig(n))
    put(f"p_{sp}_covey_pct", 100 * p_any, pct(p_any))
    put(f"p_{sp}_covey_one_in", 1 / p_any, sig(1 / p_any))
# timed observer scenario and detection-limit bound (M1, M3)
put("observer_window_hours", v("observer_window_hours"), sig(v("observer_window_hours")))
put("observer_factor", 24/v("observer_window_hours"), sig(24/v("observer_window_hours"),1))
put("p_grey_timed_pct", 100*p_grey*24/v("observer_window_hours"), pct1(p_grey*24/v("observer_window_hours")))
put("p_red_timed_pct", 100*p_red*24/v("observer_window_hours"), pct1(p_red*24/v("observer_window_hours")))
put("roost_nights", 927, "927")
put("roost_bound_pct", 100*3/927, pct(3/927))
for h in (1000,10000,100000):
    put(f"detect_{h}_min_week", 3/h*7*24*60, sig(3/h*7*24*60,1))
# rejected naive metric: uniform choice among all trees, ignoring behaviour,
# i.e. pear share alone, and a second naive version with half of life in trees
put("naive_uniform_pct", 100 * share, pct(share))
put("naive_over_grey", share / p_grey, sig(share / p_grey))
put("naive_over_red", share / p_red, sig(share / p_red))
# flip thresholds: tree minutes needed for a 1 percent instant probability
put("flip_red_minutes_day_1pct", 0.01 / share * 24 * 60, sig(0.01 / share * 24 * 60))
put("flip_share_red_1pct", 0.01 / red_tree_frac, sig(0.01 / red_tree_frac))
put("flip_share_grey_1pct", 0.01 / grey_tree_frac, sig(0.01 / grey_tree_frac))

# Monte Carlo over log-uniform ranges for the two guessed factors.
# Central values are the geometric means of the stated ranges only where the
# range was built that way; medians are reported beside the deterministic
# central case rather than replacing it.
N = 400_000
def logu(name, n=N):
    lo, hi = inp[name]["low"], inp[name]["high"]
    return np.exp(rng.uniform(math.log(lo), math.log(hi), n))
mc_density = logu("farmland_tree_density_per_ha")
mc_pref = logu("pear_preference_multiplier")
mc_share = np.minimum(0.99, pear_trees/(v("agricultural_land_ha")*mc_density)*mc_pref)
mc_grey = logu("grey_tree_minutes_per_week") / (7 * 24 * 60) * mc_share
mc_red = logu("red_tree_minutes_per_day") / (24 * 60) * mc_share
for sp, arr in (("grey", mc_grey), ("red", mc_red)):
    put(f"mc_{sp}_median_pct", 100 * float(np.median(arr)), pct(float(np.median(arr))))
    put(f"mc_{sp}_p05_pct", 100 * float(np.percentile(arr, 5)), pct(float(np.percentile(arr, 5))))
    put(f"mc_{sp}_p95_pct", 100 * float(np.percentile(arr, 95)), pct(float(np.percentile(arr, 95))))
# variance shares on log scale, analytic for independent log-uniform factors
def logvar(name):
    lo, hi = inp[name]["low"], inp[name]["high"]
    return (math.log(hi / lo) ** 2) / 12
for sp, tname in (("grey", "grey_tree_minutes_per_week"), ("red", "red_tree_minutes_per_day")):
    vt, vs, vp = logvar(tname), logvar("farmland_tree_density_per_ha"), logvar("pear_preference_multiplier")
    tot=vt+vs+vp
    put(f"varshare_{sp}_time_pct", 100*vt/tot, sig(100*vt/tot)+r"\%")
    put(f"varshare_{sp}_share_pct", 100*vs/tot, sig(100*vs/tot)+r"\%")
    put(f"varshare_{sp}_pref_pct", 100*vp/tot, sig(100*vp/tot)+r"\%")

# one-at-a-time stress tests for estimand 1
stress_rows = []
def stress(label, p_g, p_r):
    stress_rows.append(dict(label=label, p_grey=p_g, p_red=p_r))
stress("central", p_grey, p_red)
stress("pear prevalence low", grey_tree_frac*share_low, red_tree_frac*share_low)
stress("pear prevalence high", grey_tree_frac*share_high, red_tree_frac*share_high)
stress("tree time low",
       inp["grey_tree_minutes_per_week"]["low"] / (7 * 24 * 60) * share,
       inp["red_tree_minutes_per_day"]["low"] / (24 * 60) * share)
stress("tree time high",
       inp["grey_tree_minutes_per_week"]["high"] / (7 * 24 * 60) * share,
       inp["red_tree_minutes_per_day"]["high"] / (24 * 60) * share)
stress("global pear share", grey_tree_frac * global_pear_share,
       red_tree_frac * global_pear_share)
stress("orchard pear share", grey_tree_frac * v("orchard_pear_share"),
       red_tree_frac * v("orchard_pear_share"))
stress("preference low", p_grey*inp["pear_preference_multiplier"]["low"], p_red*inp["pear_preference_multiplier"]["low"])
stress("preference high", p_grey*inp["pear_preference_multiplier"]["high"], p_red*inp["pear_preference_multiplier"]["high"])
with open(os.path.join(ROOT, "results/stress_estimand1.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["label", "p_grey", "p_red"]); w.writeheader()
    w.writerows(stress_rows)
put("stress_grey_min_pct", 100 * min(r["p_grey"] for r in stress_rows[1:6]+stress_rows[7:9]),
    pct(min(r["p_grey"] for r in stress_rows[1:6]+stress_rows[7:9])))
put("stress_grey_max_pct", 100 * max(r["p_grey"] for r in stress_rows[1:6]+stress_rows[7:9]),
    pct(max(r["p_grey"] for r in stress_rows[1:6]+stress_rows[7:9])))
put("stress_red_min_pct", 100 * min(r["p_red"] for r in stress_rows[1:6]+stress_rows[7:9]),
    pct(min(r["p_red"] for r in stress_rows[1:6]+stress_rows[7:9])))
put("stress_red_max_pct", 100 * max(r["p_red"] for r in stress_rows[1:6]+stress_rows[7:9]),
    pct(max(r["p_red"] for r in stress_rows[1:6]+stress_rows[7:9])))

# ------------------------------------------------------------- estimand 2
steps = ["gift_source_bird", "gift_source_tree", "gift_same_day", "gift_stay_in_tree"]
for s in steps:
    put(s + "_pct", 100 * v(s), pct(v(s)))
    put(s + "_low_pct", 100 * inp[s]["low"], pct(inp[s]["low"]))
    put(s + "_high_pct", 100 * inp[s]["high"], pct(inp[s]["high"]))
p_assembled = v("gift_source_bird") * v("gift_source_tree") * v("gift_same_day")
p_given_literal = p_assembled * v("gift_stay_in_tree")
put("p_given_assembled_pct", 100 * p_assembled, pct1(p_assembled))
put("p_given_literal_pct", 100 * p_given_literal, pct1(p_given_literal))
put("p_ornament_pct", 100 * v("ornament_success"), pct(v("ornament_success")))
# stress: all steps low / all steps high, and stay step alone
p_low = math.prod(inp[s]["low"] for s in steps)
p_high = math.prod(inp[s]["high"] for s in steps)
put("p_given_low_pct", 100 * p_low, pct(p_low))
put("p_given_high_pct", 100 * p_high, pct(p_high))
put("p_given_stay_low_pct", 100 * p_assembled * inp["gift_stay_in_tree"]["low"],
    pct(p_assembled * inp["gift_stay_in_tree"]["low"]))
put("p_given_stay_high_pct", 100 * p_assembled * inp["gift_stay_in_tree"]["high"],
    pct(p_assembled * inp["gift_stay_in_tree"]["high"]))
# unconditional
p_uncond = v("gift_attempt_rate") * p_given_literal
put("attempt_rate", v("gift_attempt_rate"), sig(v("gift_attempt_rate")))
put("attempt_one_in", 1 / v("gift_attempt_rate"), sig(1 / v("gift_attempt_rate")))
put("p_uncond_pct", 100 * p_uncond, pct(p_uncond))
put("p_uncond_one_in", 1 / p_uncond, sig(1 / p_uncond))
put("p_uncond_low_pct", 100 * inp["gift_attempt_rate"]["low"] * p_given_literal,
    pct(inp["gift_attempt_rate"]["low"] * p_given_literal))
put("p_uncond_high_pct", 100 * inp["gift_attempt_rate"]["high"] * p_given_literal,
    pct(inp["gift_attempt_rate"]["high"] * p_given_literal))
# price anchors
partridge_price, tree_price = 20.18, 410.00
put("partridge_price", partridge_price, money(partridge_price))
put("tree_price", tree_price, money(tree_price))
put("pair_price", partridge_price + tree_price, money(partridge_price + tree_price))
put("tree_price_share_pct", 100 * tree_price / (partridge_price + tree_price),
    pct(tree_price / (partridge_price + tree_price)))
put("pair_vs_bird_price", (partridge_price + tree_price) / partridge_price,
    sig((partridge_price + tree_price) / partridge_price))
# expected cost per successful literal presentation if failed attempts are
# paid for at the pair price and repeated independently
put("cost_per_success", (partridge_price + tree_price) / p_given_literal,
    sig((partridge_price + tree_price) / p_given_literal))

# ------------------------------------------------------------- estimand 3
for g in gifts:
    g["repetitions"] = 13 - g["k"]          # days on which gift k is delivered
    g["units_total"] = g["k"] * g["repetitions"]
    g["cost_true"] = g["repetitions"] * g["price"]
total_units = sum(g["units_total"] for g in gifts)
one_set_units = sum(g["k"] for g in gifts)
one_set_cost = sum(g["price"] for g in gifts)
true_cost = sum(g["cost_true"] for g in gifts)
birds_total = sum(g["units_total"] for g in gifts if g["category"] in ("bird", "bird_and_tree"))
rings_total = sum(g["units_total"] for g in gifts if g["category"] == "ring")
performers_total = sum(g["units_total"] for g in gifts if g["category"] == "performer")
trees_total = 12  # one pear tree rides with each of the 12 partridge deliveries
day12_units = sum(range(1, 13))
put("total_units", total_units, f"{total_units:,}")
put("one_set_units", one_set_units, sig(one_set_units))
put("day12_units", day12_units, sig(day12_units))
put("birds_total", birds_total, f"{birds_total:,}")
put("rings_total", rings_total, sig(rings_total))
put("performers_total", performers_total, f"{performers_total:,}")
put("trees_total", trees_total, sig(trees_total))
put("partridges_total", gifts[0]["units_total"], sig(gifts[0]["units_total"]))
put("one_set_cost", one_set_cost, money(one_set_cost))
put("true_cost", true_cost, money(true_cost))
put("true_vs_one_set", true_cost / one_set_cost, sig(true_cost / one_set_cost))
put("cost_per_unit_true", true_cost / total_units, sig(true_cost / total_units))
# published totals, held out of the fit and used only as the reality check
published_one_set, published_true = 52983.24, 223602.76
put("published_one_set", published_one_set, money(published_one_set))
put("published_true", published_true, money(published_true))
put("reality_diff_true", abs(true_cost - published_true), money(abs(true_cost - published_true)))
put("reality_diff_one_set", abs(one_set_cost - published_one_set),
    money(abs(one_set_cost - published_one_set)))
# category cost shares of the true cost
cat_cost = {}
for g in gifts:
    cat_cost[g["category"]] = cat_cost.get(g["category"], 0) + g["cost_true"]
for cat in ("bird", "ring", "performer", "bird_and_tree"):
    put(f"cost_share_{cat}_pct", 100 * cat_cost[cat] / true_cost, pct(cat_cost[cat] / true_cost))
put("swans_lords_share_pct",
    100 * (gifts[6]["cost_true"] + gifts[9]["cost_true"]) / true_cost,
    pct((gifts[6]["cost_true"] + gifts[9]["cost_true"]) / true_cost))
put("pair_true_cost", gifts[0]["cost_true"], money(gifts[0]["cost_true"]))
put("pair_true_share_pct", 100 * gifts[0]["cost_true"] / true_cost,
    pct(gifts[0]["cost_true"] / true_cost))

# joint procurement probability, category unit success rates
p_units = (v("unit_success_bird") ** birds_total
           * v("unit_success_ring") ** rings_total
           * v("unit_success_performer") ** performers_total
           * v("unit_success_tree") ** trees_total)
p_schedule = v("day_schedule_success") ** 12
p_full_assembled = p_units * p_schedule
p_full_literal = p_full_assembled * v("gift_stay_in_tree") ** 12
for name in ("unit_success_bird", "unit_success_ring", "unit_success_performer",
             "unit_success_tree", "day_schedule_success"):
    put(name + "_pct", 100 * v(name), pct(v(name)))
put("p_units_pct", 100 * p_units, pct1(p_units))
put("p_schedule_pct", 100 * p_schedule, pct(p_schedule))
put("p_full_assembled_pct", 100 * p_full_assembled, pct1(p_full_assembled))
put("p_full_literal_pct", 100 * p_full_literal, pct1(p_full_literal))
put("p_full_literal_one_in", 1 / p_full_literal, sig(1 / p_full_literal))
put("stay_twelve_pct", 100 * v("gift_stay_in_tree") ** 12, pct(v("gift_stay_in_tree") ** 12))
# uniform per-unit success benchmarks over all 364 units
for tag, pu in (("u98", 0.98), ("u99", 0.99), ("u995", 0.995), ("u999", 0.999)):
    put(f"p_uniform_{tag}_pct", 100 * pu ** total_units, pct(pu ** total_units))
# stress: performer success low/high, bird success low/high (assembled version)
def full_with(**over):
    vals = {n: v(n) for n in ("unit_success_bird", "unit_success_ring",
                              "unit_success_performer", "unit_success_tree",
                              "day_schedule_success")}
    vals.update(over)
    return (vals["unit_success_bird"] ** birds_total * vals["unit_success_ring"] ** rings_total
            * vals["unit_success_performer"] ** performers_total
            * vals["unit_success_tree"] ** trees_total * vals["day_schedule_success"] ** 12)
put("p_full_perf_low_pct", 100 * full_with(unit_success_performer=inp["unit_success_performer"]["low"]),
    pct(full_with(unit_success_performer=inp["unit_success_performer"]["low"])))
put("p_full_perf_high_pct", 100 * full_with(unit_success_performer=inp["unit_success_performer"]["high"]),
    pct(full_with(unit_success_performer=inp["unit_success_performer"]["high"])))
put("p_full_bird_low_pct", 100 * full_with(unit_success_bird=inp["unit_success_bird"]["low"]),
    pct(full_with(unit_success_bird=inp["unit_success_bird"]["low"])))
put("p_full_bird_high_pct", 100 * full_with(unit_success_bird=inp["unit_success_bird"]["high"]),
    pct(full_with(unit_success_bird=inp["unit_success_bird"]["high"])))
put("p_full_stay_low_pct", 100 * p_full_assembled * inp["gift_stay_in_tree"]["low"] ** 12,
    pct(p_full_assembled * inp["gift_stay_in_tree"]["low"] ** 12))
put("p_full_stay_high_pct", 100 * p_full_assembled * inp["gift_stay_in_tree"]["high"] ** 12,
    pct(p_full_assembled * inp["gift_stay_in_tree"]["high"] ** 12))
# flip threshold: uniform per-unit success needed for a 50 percent full list
put("flip_uniform_unit_pct", 100 * 0.5 ** (1 / total_units), r"99.81\%")
put("expected_failed_units", total_units * (1 - 0.99), sig(total_units * (1 - 0.99)))
# ratio headlines for the abstract and conclusion
put("given_vs_natural_red", p_given_literal / p_red, sig(p_given_literal / p_red,1))

# Monte Carlo intervals for estimands 2 and 3 (M5): uniform over stated ranges
def unif(name,n=N): return rng.uniform(inp[name]["low"], inp[name]["high"], n)
mc_assembled = unif("gift_source_bird")*unif("gift_source_tree")*unif("gift_same_day")
mc_given = mc_assembled*unif("gift_stay_in_tree")
mc_full = (unif("unit_success_bird")**birds_total*unif("unit_success_ring")**rings_total
           *unif("unit_success_performer")**performers_total*unif("unit_success_tree")**trees_total
           *unif("day_schedule_success")**12)
mc_full_literal = mc_full*unif("gift_stay_in_tree")**12
for name,arr in (("mc_given_assembled",mc_assembled),("mc_given_literal",mc_given),
                 ("mc_full_assembled",mc_full),("mc_full_literal",mc_full_literal)):
    for q,lab in ((50,"median"),(5,"p05"),(95,"p95")):
        val=float(np.percentile(arr,q)); put(f"{name}_{lab}_pct",100*val,pct1(val))
put("p_units_no_rings_pct",100*p_units/v("unit_success_ring")**rings_total,pct1(p_units/v("unit_success_ring")**rings_total))
put("ring_failure_share_pct",100*(1-v("unit_success_ring")**rings_total),pct(1-v("unit_success_ring")**rings_total))
put("internet_pair_price",570.18,money(570.18)); put("internet_one_set",57216.78,money(57216.78))
# reconciliation stress: partridge pairs at gift-chain rates instead of unit rates
p_full_gift_rates = p_full_assembled/(v("unit_success_bird")*v("unit_success_tree"))**12 * p_assembled**12
put("p_full_gift_rates_pct",100*p_full_gift_rates,pct1(p_full_gift_rates))
put("gift_rates_factor",p_full_assembled/p_full_gift_rates,sig(p_full_assembled/p_full_gift_rates))
# per-day cumulative table for figures and the appendix table
rows, cum_units, cum_cost = [], 0, 0.0
for d in range(1, 13):
    day_units = d * (d + 1) // 2
    day_cost = sum(g["price"] for g in gifts if g["k"] <= d)
    cum_units += day_units; cum_cost += day_cost
    rows.append(dict(day=d, day_units=day_units, cum_units=cum_units,
                     day_cost=round(day_cost, 2), cum_cost=round(cum_cost, 2)))
with open(os.path.join(ROOT, "results/by_day.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(os.path.join(ROOT, "results/gift_table.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["k", "gift", "price_set_usd", "repetitions",
                                      "units_total", "cost_true_usd", "category"])
    w.writeheader()
    for g in gifts:
        w.writerow(dict(k=g["k"], gift=g["gift"], price_set_usd=g["price"],
                        repetitions=g["repetitions"], units_total=g["units_total"],
                        cost_true_usd=round(g["cost_true"], 2), category=g["category"]))
# headline comparison table for figures
def q(arr,x): return float(np.percentile(arr,x))
headline = [
    ("Grey partridge, time share", p_grey, q(mc_grey,5), q(mc_grey,95)),
    ("Red-legged partridge, time share", p_red, q(mc_red,5), q(mc_red,95)),
    ("Tree-using songbird, time share", p_arboreal, 0.5*q(mc_share,5), 0.5*q(mc_share,95)),
    ("Full list, literal", p_full_literal, q(mc_full_literal,5), q(mc_full_literal,95)),
    ("Full list, assembled", p_full_assembled, q(mc_full,5), q(mc_full,95)),
    ("Deliberate gift, literal", p_given_literal, q(mc_given,5), q(mc_given,95)),
    ("Deliberate gift, assembled", p_assembled, q(mc_assembled,5), q(mc_assembled,95)),
    ("Ornament version", v("ornament_success"), inp["ornament_success"]["low"], inp["ornament_success"]["high"]),
]
with open(os.path.join(ROOT, "results/headline.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["label", "probability", "low", "high"])
    w.writerows(headline)

json.dump(R, open(os.path.join(ROOT, "results/summary.json"), "w"), indent=1, sort_keys=True)
json.dump(P, open(os.path.join(ROOT, "results/placeholders.json"), "w"), indent=1, sort_keys=True)
print(f"p_grey={p_grey:.3g} p_red={p_red:.3g} p_given={p_given_literal:.3g} "
      f"p_full_assembled={p_full_assembled:.3g} p_full_literal={p_full_literal:.3g}")
print(f"units={total_units} one_set=${one_set_cost:,.2f} true=${true_cost:,.2f}")

# appendix table fragments, generated so the printed tables cannot drift
with open(os.path.join(ROOT, "results/gift_table.tex"), "w") as fh:
    for g in gifts:
        fh.write(f"{g['k']} & {g['gift']} & {g['price']:,.2f} & {g['repetitions']} & "
                 f"{g['units_total']} & {g['cost_true']:,.2f} \\\\\n")
    fh.write("\\bottomrule\n")
with open(os.path.join(ROOT, "results/by_day.tex"), "w") as fh:
    for r in rows:
        fh.write(f"{r['day']} & {r['day_units']} & {r['cum_units']} & "
                 f"{r['day_cost']:,.2f} & {r['cum_cost']:,.2f} \\\\\n")
with open(os.path.join(ROOT, "results/by_day.tex"), "a") as fh:
    fh.write("\\bottomrule\n")
