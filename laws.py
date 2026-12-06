"""Catalogue des 10 lois : définition, conditions, formule, E(X), V(X), exemple BTP, paramètres."""
from scipy import stats

LAWS = {
 "Bernoulli": dict(kind="discrete", params={"p": (0.01, 0.99, 0.3, 0.01)},
   make=lambda p: stats.bernoulli(p["p"]),
   definition="Expérience à deux issues : succès (1) avec probabilité p, échec (0) avec 1−p.",
   conditions="Une seule épreuve, deux issues exclusives, p constant.",
   formula="P(X=k) = p^k (1−p)^(1−k), k ∈ {0,1}",
   mean="p", var="p(1−p)",
   example="Une poutre testée est-elle conforme ? (p = taux de conformité)."),
 "Binomiale": dict(kind="discrete", params={"n": (1, 100, 20, 1), "p": (0.01, 0.99, 0.2, 0.01)},
   make=lambda p: stats.binom(int(p["n"]), p["p"]),
   definition="Nombre de succès sur n épreuves de Bernoulli indépendantes.",
   conditions="n fixé, épreuves indépendantes, même p.",
   formula="P(X=k) = C(n,k) p^k (1−p)^(n−k)",
   mean="np", var="np(1−p)",
   example="Sur 20 éprouvettes de béton, nombre de non-conformes (p = 0,2)."),
 "Poisson": dict(kind="discrete", params={"lambda": (0.1, 50.0, 3.0, 0.1)},
   make=lambda p: stats.poisson(p["lambda"]),
   definition="Nombre d'événements rares survenant dans un intervalle de temps/espace fixé.",
   conditions="Événements indépendants, taux moyen λ constant, rares.",
   formula="P(X=k) = e^(−λ) λ^k / k!",
   mean="λ", var="λ",
   example="Nombre d'accidents par mois sur un chantier (λ = 3)."),
 "Géométrique": dict(kind="discrete", params={"p": (0.01, 0.99, 0.2, 0.01)},
   make=lambda p: stats.geom(p["p"]),
   definition="Rang du premier succès dans une suite d'épreuves de Bernoulli indépendantes.",
   conditions="Épreuves indépendantes, même p, on s'arrête au 1er succès.",
   formula="P(X=k) = (1−p)^(k−1) p, k ≥ 1",
   mean="1/p", var="(1−p)/p²",
   example="Nombre d'essais avant d'obtenir une carotte de béton non conforme."),
 "Hypergéométrique": dict(kind="discrete", params={"N": (10, 500, 100, 1), "K": (1, 500, 20, 1), "n": (1, 100, 15, 1)},
   make=lambda p: stats.hypergeom(int(p["N"]), int(min(p["K"], p["N"])), int(min(p["n"], p["N"]))),
   definition="Nombre de succès dans un tirage sans remise de n éléments dans une population de N contenant K succès.",
   conditions="Population finie, tirage sans remise.",
   formula="P(X=k) = C(K,k) C(N−K,n−k) / C(N,n)",
   mean="nK/N", var="n(K/N)(1−K/N)(N−n)/(N−1)",
   example="Lot de 100 sacs de ciment dont 20 défectueux : on en contrôle 15."),
 "Uniforme": dict(kind="continuous", params={"a": (0.0, 100.0, 0.0, 0.5), "b": (1.0, 200.0, 10.0, 0.5)},
   make=lambda p: stats.uniform(p["a"], max(p["b"] - p["a"], 1e-6)),
   definition="Toutes les valeurs de [a, b] sont équiprobables.",
   conditions="Variable bornée sans valeur privilégiée.",
   formula="f(x) = 1/(b−a) sur [a,b]",
   mean="(a+b)/2", var="(b−a)²/12",
   example="Heure d'arrivée d'un camion de béton entre 8 h et 10 h."),
 "Normale": dict(kind="continuous", params={"mu": (-100.0, 500.0, 30.0, 0.5), "sigma": (0.1, 100.0, 4.0, 0.1)},
   make=lambda p: stats.norm(p["mu"], p["sigma"]),
   definition="Loi en cloche symétrique, résultat de nombreuses petites causes additives.",
   conditions="Variable continue symétrique ; théorème central limite.",
   formula="f(x) = 1/(σ√(2π)) · exp(−(x−μ)²/(2σ²))",
   mean="μ", var="σ²",
   example="Résistance à la compression du béton (μ = 30 MPa, σ = 4 MPa)."),
 "Exponentielle": dict(kind="continuous", params={"lambda": (0.01, 10.0, 0.5, 0.01)},
   make=lambda p: stats.expon(scale=1 / p["lambda"]),
   definition="Temps d'attente entre deux événements d'un processus de Poisson ; sans mémoire.",
   conditions="Taux de panne constant.",
   formula="f(x) = λ e^(−λx), x ≥ 0",
   mean="1/λ", var="1/λ²",
   example="Durée de vie d'une grue avant une panne (taux constant)."),
 "Gamma": dict(kind="continuous", params={"k": (0.1, 20.0, 2.0, 0.1), "theta": (0.1, 20.0, 2.0, 0.1)},
   make=lambda p: stats.gamma(p["k"], scale=p["theta"]),
   definition="Somme de k temps d'attente exponentiels ; généralise l'exponentielle.",
   conditions="Variable positive asymétrique.",
   formula="f(x) = x^(k−1) e^(−x/θ) / (Γ(k) θ^k)",
   mean="kθ", var="kθ²",
   example="Durée totale de k tâches successives d'un chantier."),
 "Weibull": dict(kind="continuous", params={"k": (0.2, 10.0, 1.5, 0.1), "lam": (0.1, 100.0, 10.0, 0.1)},
   make=lambda p: stats.weibull_min(p["k"], scale=p["lam"]),
   definition="Modélise des durées de vie ; k<1 pannes précoces, k=1 exponentielle, k>1 usure.",
   conditions="Variable positive ; taux de défaillance variable.",
   formula="f(x) = (k/λ)(x/λ)^(k−1) exp(−(x/λ)^k)",
   mean="λ Γ(1+1/k)", var="λ²[Γ(1+2/k) − Γ²(1+1/k)]",
   example="Fatigue d'un matériau, défaillance d'un équipement vieillissant."),
}


def fit_law(name, data):
    """Estime les paramètres d'une loi continue par maximum de vraisemblance. Retourne (frozen_dist, dict)."""
    import numpy as np
    d = np.asarray(data, float)
    if name == "Normale":
        mu, s = stats.norm.fit(d); return stats.norm(mu, s), {"mu": mu, "sigma": s}
    if name == "Exponentielle":
        _, sc = stats.expon.fit(d, floc=0); return stats.expon(scale=sc), {"lambda": 1 / sc}
    if name == "Gamma":
        k, _, th = stats.gamma.fit(d, floc=0); return stats.gamma(k, scale=th), {"k": k, "theta": th}
    if name == "Weibull":
        k, _, lam = stats.weibull_min.fit(d, floc=0); return stats.weibull_min(k, scale=lam), {"k": k, "lam": lam}
    if name == "Uniforme":
        a, b = d.min(), d.max(); return stats.uniform(a, b - a), {"a": a, "b": b}
    if name == "Poisson":
        l = d.mean(); return stats.poisson(l), {"lambda": l}
    if name == "Géométrique":
        p = 1 / d.mean(); return stats.geom(p), {"p": p}
    raise ValueError("Loi non ajustable automatiquement sur cet échantillon.")
