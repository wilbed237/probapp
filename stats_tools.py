"""Outils statistiques : descriptifs, intervalles de confiance, tests d'ajustement, probas conditionnelles."""
import numpy as np
import pandas as pd
from scipy import stats


def descriptive(x) -> dict:
    x = pd.Series(x, dtype=float).dropna()
    mode = x.mode()
    return {"n": len(x), "moyenne": x.mean(), "médiane": x.median(),
            "mode": mode.iloc[0] if len(mode) else np.nan,
            "variance (éch.)": x.var(ddof=1), "écart-type (éch.)": x.std(ddof=1),
            "min": x.min(), "max": x.max()}


def frequencies(x, bins=10) -> pd.DataFrame:
    x = pd.Series(x, dtype=float).dropna()
    if x.nunique() <= 15:
        vc = x.value_counts().sort_index()
        df = vc.rename("effectif").to_frame()
    else:
        df = pd.cut(x, bins=bins).value_counts().sort_index().rename("effectif").to_frame()
        df.index = df.index.astype(str)
    df["fréquence relative"] = df["effectif"] / df["effectif"].sum()
    df["fréquence cumulée"] = df["fréquence relative"].cumsum()
    return df


def mean_ci(x, level=0.95):
    """IC de la moyenne (Student) : x̄ ± t(n−1) · s/√n."""
    x = np.asarray(x, float); n = len(x)
    m, se = x.mean(), x.std(ddof=1) / np.sqrt(n)
    t = stats.t.ppf((1 + level) / 2, n - 1)
    return m, m - t * se, m + t * se, t, se


def gof_tests(data, dist, n_params, bins=8):
    """Kolmogorov-Smirnov (continues) et khi-deux. Retourne un dict de résultats.
    Remarque : p-valeurs approximatives car paramètres estimés sur les données."""
    d = np.asarray(data, float)
    res = {}
    if hasattr(dist, "pdf"):
        ks = stats.kstest(d, dist.cdf)
        res["KS"] = (ks.statistic, ks.pvalue)
    edges = np.quantile(d, np.linspace(0, 1, bins + 1))
    edges = np.unique(edges)
    if len(edges) > 3:
        obs, _ = np.histogram(d, bins=edges)
        cdf = dist.cdf(edges); cdf[0], cdf[-1] = (0.0 if hasattr(dist, "pdf") else cdf[0]), 1.0
        exp = np.diff(cdf) * len(d)
        mask = exp > 0
        obs, exp = obs[mask], exp[mask]
        exp = exp * obs.sum() / exp.sum()
        dof = max(len(obs) - 1 - n_params, 1)
        chi2 = ((obs - exp) ** 2 / exp).sum()
        res["Khi-deux"] = (chi2, stats.chi2.sf(chi2, dof), dof)
    return res


def conditional_prob(df: pd.DataFrame, a_mask, b_mask):
    """P(A), P(B), P(A∩B), P(A|B), P(B|A) et verdict d'indépendance empirique."""
    pa, pb = a_mask.mean(), b_mask.mean()
    pab = (a_mask & b_mask).mean()
    pa_b = pab / pb if pb > 0 else np.nan
    pb_a = pab / pa if pa > 0 else np.nan
    indep = np.isclose(pab, pa * pb, atol=0.02)
    return dict(P_A=pa, P_B=pb, P_AB=pab, P_A_sachant_B=pa_b, P_B_sachant_A=pb_a,
                P_A_x_P_B=pa * pb, independants=bool(indep))
