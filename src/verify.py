#!/usr/bin/env python3
"""Checks that can fail.  Exit nonzero on any failure.

The headline probabilities are recomputed here from the raw input files by
a second route with no random draws, the gift counts and costs are
recomputed by two different summations, and the reality check compares the
recomputed true cost against the published total that was held out of the
fit."""
import csv, json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, "results/summary.json")))
fails = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail else ""))
    if not ok:
        fails.append(name)

inp = {}
with open(os.path.join(ROOT, "data/inputs.csv")) as fh:
    for row in csv.DictReader(fh):
        inp[row["name"]] = float(row["value"])
gifts = []
with open(os.path.join(ROOT, "data/gift_prices.csv")) as fh:
    for row in csv.DictReader(fh):
        gifts.append((int(row["k"]), float(row["price_set_usd"])))

# 1. Deterministic recompute of estimand 1, no random draws.
share = (inp["pear_area_ha"]*inp["pear_density_per_ha"]/(inp["agricultural_land_ha"]*inp["farmland_tree_density_per_ha"])
         * inp["pear_preference_multiplier"])
p_grey = inp["grey_tree_minutes_per_week"] / (7 * 1440) * share
p_red = inp["red_tree_minutes_per_day"] / 1440 * share
check("grey headline recompute", abs(100 * p_grey - R["p_grey_pct"]) < 1e-9,
      f"{100*p_grey:.3g}% vs stored {R['p_grey_pct']:.3g}%")
check("red headline recompute", abs(100 * p_red - R["p_red_pct"]) < 1e-9,
      f"{100*p_red:.3g}% vs stored {R['p_red_pct']:.3g}%")
check("red exceeds grey", p_red > 100 * p_grey, f"ratio {p_red/p_grey:.3g}")
check("probabilities bounded", all(0 < R[k] < 100 for k in
      ("p_grey_pct", "p_red_pct", "p_given_literal_pct",
       "p_full_assembled_pct", "p_full_literal_pct")))
check("ground plus tree closes",
      abs(R["grey_ground_pct"] + R["grey_any_tree_pct"] - 100) < 1e-6
      and abs(R["red_ground_pct"] + R["red_any_tree_pct"] - 100) < 1e-6)

# 2. Global pear share recomputed from area, density, and tree count.
pear_trees = inp["pear_area_ha"] * inp["pear_density_per_ha"]
check("pear tree count", abs(pear_trees / 1e6 - R["pear_trees_million"]) < 1e-6,
      f"{pear_trees/1e6:.4g} million")
check("global pear share below farmland share",
      pear_trees / inp["global_trees"] < share,
      f"global {100*pear_trees/inp['global_trees']:.3g}% vs farmland {100*share:.3g}%")
# Yield sanity: implied tonnes per hectare must sit in a plausible orchard
# band, which checks the area and production inputs against each other.
yield_t_ha = inp["pear_production_t"] / inp["pear_area_ha"]
check("implied pear yield plausible", 5 < yield_t_ha < 60, f"{yield_t_ha:.3g} t/ha")

# 3. Gift counts by two routes: tetrahedral formula and explicit sum.
units_formula = 12 * 13 * 14 // 6
units_sum = sum(k * (13 - k) for k, _ in gifts)
units_by_day = sum(d * (d + 1) // 2 for d in range(1, 13))
check("gift count three ways", units_formula == units_sum == units_by_day == 364,
      f"{units_formula} {units_sum} {units_by_day}")
check("stored total units", R["total_units"] == 364)
check("category units close",
      R["birds_total"] + R["rings_total"] + R["performers_total"] == 364,
      f"{R['birds_total']:.0f}+{R['rings_total']:.0f}+{R['performers_total']:.0f}")
check("day twelve units", R["day12_units"] == 78)

# 4. Costs, and the reality check against the published totals held out of
#    the fit.  Item prices are inputs; the published totals are not.
one_set = sum(p for _, p in gifts)
true_cost = sum((13 - k) * p for k, p in gifts)
true_by_day = sum(sum(p for k, p in gifts if k <= d) for d in range(1, 13))
check("true cost two summations", abs(true_cost - true_by_day) < 0.01,
      f"${true_cost:,.2f} vs ${true_by_day:,.2f}")
check("TRANSCRIPTION one-set total vs published", abs(one_set - 52983.24) < 0.01,
      f"recomputed ${one_set:,.2f} vs published $52,983.24")
check("TRANSCRIPTION true cost vs published", abs(true_cost - 223602.76) < 0.01,
      f"recomputed ${true_cost:,.2f} vs published $223,602.76")

# 5. Estimand 2 and 3 joint probabilities recomputed independently.
p_given = (inp["gift_source_bird"] * inp["gift_source_tree"]
           * inp["gift_same_day"] * inp["gift_stay_in_tree"])
check("given literal recompute", abs(100 * p_given - R["p_given_literal_pct"]) < 1e-9,
      f"{100*p_given:.3g}%")
p_full = (inp["unit_success_bird"] ** 184 * inp["unit_success_ring"] ** 40
          * inp["unit_success_performer"] ** 140 * inp["unit_success_tree"] ** 12
          * inp["day_schedule_success"] ** 12)
check("full assembled recompute", abs(100 * p_full - R["p_full_assembled_pct"]) < 1e-9,
      f"{100*p_full:.3g}%")
check("literal below assembled",
      R["p_full_literal_pct"] < R["p_full_assembled_pct"] / 1000,
      f"literal {R['p_full_literal_pct']:.3g}% assembled {R['p_full_assembled_pct']:.3g}%")
check("uniform benchmark monotone",
      R["p_uniform_u98_pct"] < R["p_uniform_u99_pct"]
      < R["p_uniform_u995_pct"] < R["p_uniform_u999_pct"])
check("flip uniform unit success",
      abs((R["flip_uniform_unit_pct"] / 100) ** 364 - 0.5) < 1e-9,
      f"{R['flip_uniform_unit_pct']:.4g}% per unit")

# 6. Monte Carlo medians near the deterministic central case, variance
#    shares summing to 100, and stress ranges bracketing the headline.
for sp in ("grey", "red"):
    ratio = R[f"mc_{sp}_median_pct"] / R[f"p_{sp}_pct"]
    check(f"MC median {sp} near central", 0.2 < ratio < 5, f"ratio {ratio:.2f}")
    check(f"MC interval {sp} ordered",
          R[f"mc_{sp}_p05_pct"] < R[f"mc_{sp}_median_pct"] < R[f"mc_{sp}_p95_pct"])
    s = R[f"varshare_{sp}_time_pct"] + R[f"varshare_{sp}_share_pct"] + R[f"varshare_{sp}_pref_pct"]
    check(f"variance shares {sp} sum", abs(s - 100) < 0.5, f"{s:.1f}%")
    check(f"stress bracket {sp}",
          R[f"stress_{sp}_min_pct"] < R[f"p_{sp}_pct"] < R[f"stress_{sp}_max_pct"])

# 7. Inputs are labelled, and the guessed steps really are labelled guessed.
with open(os.path.join(ROOT, "data/inputs.csv")) as fh:
    rows = list(csv.DictReader(fh))
check("every input labelled", all(r["basis"] in ("data", "data_approx", "assumed")
                                  for r in rows))
check("perch budgets labelled assumed",
      all(r["basis"] == "assumed" for r in rows
          if r["name"] in ("grey_tree_minutes_per_week", "red_tree_minutes_per_day",
                           "gift_attempt_rate", "gift_stay_in_tree")))

print("base checks done")

# 8. Revision checks: per-area share, detection bound, MC intervals, gift-rate stress.
check("per-area pear share", abs(100*share - R["farmland_pear_share_pct"]) < 1e-9,
      f"{100*share:.3g}%")
check("detection bound roost nights", abs(R["roost_bound_pct"] - 100*3/927) < 1e-9)
for name in ("mc_given_literal","mc_given_assembled","mc_full_assembled","mc_full_literal"):
    check(f"MC interval {name} ordered",
          R[f"{name}_p05_pct"] <= R[f"{name}_median_pct"] <= R[f"{name}_p95_pct"])
gift_factor = ((inp["unit_success_bird"]*inp["unit_success_tree"])/
               (inp["gift_source_bird"]*inp["gift_source_tree"]*inp["gift_same_day"]))**12
check("gift-rate stress factor", abs(gift_factor - R["gift_rates_factor"]) < 1e-6,
      f"factor {gift_factor:.3g}")
check("rings nearly inert", R["p_units_no_rings_pct"] < 1.1*R["p_units_pct"],
      f"{R['p_units_pct']:.3g}% to {R['p_units_no_rings_pct']:.3g}%")
if fails:
    print(f"{len(fails)} check(s) failed"); sys.exit(1)
print("revision checks passed")
