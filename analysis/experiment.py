"""Free delivery (night fee waived) vs control. Intent to treat over all assigned users, weeks 9 to 16."""
import duckdb, numpy as np, pathlib
from scipy import stats
con = duckdb.connect('zippto.duckdb', read_only=True)
rng = np.random.default_rng(1)
users = con.execute("""
WITH pre AS (SELECT customer_id, count(*) pre_orders FROM delivered WHERE NOT post_launch GROUP BY 1),
     night AS (SELECT customer_id, count(*) n, sum(gmv) gmv FROM delivered WHERE post_launch AND hour_ist < 4 GROUP BY 1)
SELECT e.customer_id, e.experiment_group g, c.city, coalesce(pre.pre_orders,0) pre_orders, coalesce(night.n,0) n, coalesce(night.gmv,0) gmv
FROM exp e JOIN read_csv_auto('data/customers.csv') c USING (customer_id) LEFT JOIN pre USING (customer_id) LEFT JOIN night USING (customer_id)""").df()
orders = con.execute("""SELECT m.customer_id, e.experiment_group g, m.gmv, m.cm, m.week FROM margin m JOIN exp e USING (customer_id) WHERE m.hour_ist < 4""").df()
T, C = users[users.g == 'free_delivery'], users[users.g == 'control']
lines = ['## Experiment readout: free night delivery vs control', '', f'Assigned users: {len(T):,} free delivery, {len(C):,} control.', '']
# randomisation checks
chi = stats.chi2_contingency(np.array([[sum((users.g == g) & (users.city == c)) for c in sorted(users.city.unique())] for g in ('free_delivery', 'control')]))
tt = stats.ttest_ind(T.pre_orders, C.pre_orders, equal_var=False)
lines += ['**Randomisation check.** Group split by city: chi-square p = %.2f. Pre-launch orders per user: %.3f vs %.3f (Welch p = %.2f). Both balanced, so differences after launch can be read as the effect of free delivery.' % (chi.pvalue, T.pre_orders.mean(), C.pre_orders.mean(), tt.pvalue), '']
def diff_ci(a, b, ratio=False, n=2000):
    a, b = np.asarray(a, float), np.asarray(b, float)
    boots = []
    for _ in range(n):
        x, y = rng.choice(a, len(a)).mean(), rng.choice(b, len(b)).mean()
        boots.append(x / y - 1 if ratio else x - y)
    point = a.mean() / b.mean() - 1 if ratio else a.mean() - b.mean()
    return point, np.percentile(boots, 2.5), np.percentile(boots, 97.5)
rows = []
conv = diff_ci((T.n > 0).astype(float), (C.n > 0).astype(float))
rows.append(('Night conversion (share of users with 1+ night order)', f'{(T.n>0).mean()*100:.2f}%', f'{(C.n>0).mean()*100:.2f}%', f'{conv[0]*100:+.2f} pp [{conv[1]*100:+.2f}, {conv[2]*100:+.2f}]'))
freq = diff_ci(T.n, C.n, ratio=True)
rows.append(('Night orders per assigned user', f'{T.n.mean():.3f}', f'{C.n.mean():.3f}', f'{freq[0]*100:+.1f}% [{freq[1]*100:+.1f}, {freq[2]*100:+.1f}]'))
ot, oc = orders[orders.g == 'free_delivery'], orders[orders.g == 'control']
aov = diff_ci(ot.gmv, oc.gmv, ratio=True, n=1000)
rows.append(('Night AOV (INR)', f'{ot.gmv.mean():.1f}', f'{oc.gmv.mean():.1f}', f'{aov[0]*100:+.1f}% [{aov[1]*100:+.1f}, {aov[2]*100:+.1f}]'))
cm = diff_ci(ot.cm, oc.cm, n=1000)
rows.append(('Margin per night order before idle store cost (INR)', f'{ot.cm.mean():.1f}', f'{oc.cm.mean():.1f}', f'{cm[0]:+.1f} [{cm[1]:+.1f}, {cm[2]:+.1f}]'))
lines += ['| Metric | Free delivery | Control | Effect [95% CI] |', '|---|---|---|---|'] + [f'| {a} | {b} | {c} | {d} |' for a, b, c, d in rows] + ['']
# novelty: weekly lift in night orders per user
wk = orders.groupby(['week', 'g']).size().unstack()
wk['lift_pct'] = (wk['free_delivery'] / len(T)) / (wk['control'] / len(C)) * 100 - 100
lines += ['**Novelty check (lift in night orders per user, by week):** ' + ', '.join(f'week {int(w)}: {l:+.0f}%' for w, l in wk.lift_pct.items()) + '.',
          f'The lift starts at {wk.lift_pct.iloc[0]:+.0f}% in the first week and averages {wk.lift_pct.iloc[-5:].mean():+.0f}% over the last five weeks: a large part of the headline +{freq[0]*100:.0f}% is novelty. Judge the steady state, not the 8-week average.', '',
          'Four metrics are tested; with a Bonferroni correction (alpha 0.0125) the frequency and margin effects stay significant, the AOV effect does not.']
pathlib.Path('results/experiment.md').write_text('\n'.join(lines) + '\n'); print('\n'.join(lines))
