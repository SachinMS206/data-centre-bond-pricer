"""Every idea in one table, with the odds adjusted for having tried so many (Benjamini and Hochberg, 5% false discoveries)."""
import json

from implied_dates import ROOT


def main():
    g = lambda n: json.loads((ROOT / f"study/{n}.json").read_text())  # noqa: E731
    e, a, lt, tl = g("edges"), g("launch"), g("late"), g("timeline")
    luck = g("strategy")["luck"]["best_of_all_sorts"]              # already allows for the nine ways of sorting I tried
    p = {
        "Late sites pay more on 21 December, 22 bonds": lt["shuffled_match"],
        "Late sites paid more at launch, 16 bonds": a["at_launch"]["tenant"]["shuffle_chance"],
        "Longer builds at launch returned less by December": a["gain_per_year_of_building"]["all of them"]["shuffle_chance"],
        "Longer builds at launch returned less by 31 August": next(r["shuffle_chance"] for r in tl["month_ends"] if r["date"] == "2026-08-31"),
        "Later sites widened more this autumn, tenant and debt": e["price_rose"]["2026-08-31, tenant and debt"]["shuffle_chance"],
        "Later sites widened more this autumn, starting spread too": e["price_rose_allowing_for_risk"]["shuffle_chance"],
        "Bonds that moved last month keep moving": e["momentum_attack"]["shuffle_chance"],
        "The simulation's best bonds beat its worst, month by month": luck,
    }
    order, n = sorted(p, key=p.get), len(p)
    cut = max([i + 1 for i, k in enumerate(order) if p[k] <= .05 * (i + 1) / n], default=0)
    out = {"tests": n, "survive": cut, "rows": [{"idea": k, "chance": p[k], "limit": .05 * (i + 1) / n, "survives": i < cut} for i, k in enumerate(order)]}
    (ROOT / "study/scorecard.json").write_text(json.dumps(out, indent=1) + "\n")
    for r in out["rows"]:
        print(r)


if __name__ == "__main__":
    main()
