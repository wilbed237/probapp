"""Application Streamlit : probabilités & statistiques sur données collectées (cloud DB)."""
import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

import db, laws, stats_tools as T, collect

st.set_page_config(page_title="Probabilités appliquées", page_icon="📊", layout="wide")

PAGES = ["Tableau de bord", "Collecte", "Données", "Lois de probabilité",
         "Analyse statistique", "Visualisation", "Cas génie civil", "Export"]
page = st.sidebar.radio("Navigation", PAGES)
st.sidebar.caption("Base : " + ("☁️ PostgreSQL cloud" if db.is_cloud() else "💾 SQLite locale (test)"))


def pick_dataset(key="ds"):
    try:
        ds = db.list_datasets()
    except Exception as e:
        st.error(f"Base inaccessible : {e}"); st.stop()
    if ds.empty:
        st.info("Aucun jeu de données. Va dans « Collecte »."); st.stop()
    label = ds.apply(lambda r: f"#{r.id} · {r['name']} ({r.n} obs.)", axis=1)
    i = st.selectbox("Jeu de données", range(len(ds)), format_func=lambda k: label.iloc[k], key=key)
    return ds.iloc[i], db.load_values(int(ds.iloc[i].id))


if page == "Tableau de bord":
    st.title("📊 Probabilités appliquées au génie civil")
    st.write("Collecte de données → stockage cloud → lois de probabilité → analyses statistiques.")
    try:
        ds = db.list_datasets()
        c1, c2 = st.columns(2)
        c1.metric("Jeux de données", len(ds)); c2.metric("Observations", int(ds.n.sum()) if len(ds) else 0)
        if len(ds): st.dataframe(ds, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Base inaccessible : {e}")

elif page == "Collecte":
    st.header("Collecte de données")
    t1, t2, t3 = st.tabs(["API météo (Open-Meteo)", "Fichier CSV / Excel", "Saisie manuelle"])
    with t1:
        st.caption("Source publique gratuite Open-Meteo (réanalyse ERA5). Précipitations journalières réelles.")
        c = st.columns(4)
        lat = c[0].number_input("Latitude", value=3.87); lon = c[1].number_input("Longitude", value=11.52)
        d1 = c[2].date_input("Début", pd.Timestamp("2023-01-01")); d2 = c[3].date_input("Fin", pd.Timestamp("2023-12-31"))
        var = st.selectbox("Variable", ["precipitation_sum", "temperature_2m_max", "wind_speed_10m_max"])
        name = st.text_input("Nom du jeu", "Météo Yaoundé 2023", key="n1")
        if st.button("Récupérer et enregistrer"):
            try:
                df, url = collect.fetch_open_meteo(lat, lon, str(d1), str(d2), var)
                if df.empty: raise ValueError("Aucune donnée renvoyée.")
                db.save_dataset(name, url, f"API Open-Meteo : {var}", df.value.tolist(), df.date.tolist())
                st.success(f"{len(df)} observations enregistrées."); st.line_chart(df.set_index("date").value)
            except Exception as e:
                st.error(f"Échec de la collecte : {e}")
    with t2:
        up = st.file_uploader("Fichier", type=["csv", "xlsx", "xls"])
        if up:
            try:
                df = collect.read_file(up); st.dataframe(df.head(), use_container_width=True)
                num = df.select_dtypes("number").columns.tolist()
                if not num: st.error("Aucune colonne numérique.")
                else:
                    col = st.selectbox("Colonne numérique", num)
                    name = st.text_input("Nom du jeu", up.name, key="n2")
                    if st.button("Enregistrer le fichier"):
                        v = df[col].dropna()
                        db.save_dataset(name, f"fichier:{up.name}", f"Import fichier, colonne {col}", v.tolist())
                        st.success(f"{len(v)} observations enregistrées.")
            except Exception as e:
                st.error(f"Lecture impossible : {e}")
    with t3:
        txt = st.text_area("Valeurs (séparées par espace, virgule décimale ou point-virgule)")
        name = st.text_input("Nom du jeu", "Saisie manuelle", key="n3")
        nature = st.text_input("Nature des données", "ex. résistance du béton (MPa)")
        if st.button("Enregistrer la saisie"):
            try:
                v = collect.parse_manual(txt); db.save_dataset(name, "saisie manuelle", nature, v)
                st.success(f"{len(v)} observations enregistrées.")
            except Exception as e:
                st.error(str(e))

elif page == "Données":
    st.header("Données enregistrées")
    row, vals = pick_dataset()
    st.write(f"**Source :** {row.source}  \n**Nature :** {row.nature}  \n**Créé le :** {row.created_at} (UTC)")
    st.dataframe(vals, use_container_width=True)
    if st.button("🗑️ Supprimer ce jeu"):
        db.delete_dataset(int(row.id)); st.rerun()

elif page == "Lois de probabilité":
    st.header("Lois de probabilité")
    name = st.selectbox("Loi", list(laws.LAWS))
    L = laws.LAWS[name]
    st.markdown(f"**Définition.** {L['definition']}  \n**Conditions.** {L['conditions']}")
    st.latex({"Bernoulli": r"P(X=k)=p^k(1-p)^{1-k}", "Binomiale": r"P(X=k)=\binom{n}{k}p^k(1-p)^{n-k}",
              "Poisson": r"P(X=k)=e^{-\lambda}\frac{\lambda^k}{k!}", "Géométrique": r"P(X=k)=(1-p)^{k-1}p",
              "Hypergéométrique": r"P(X=k)=\frac{\binom{K}{k}\binom{N-K}{n-k}}{\binom{N}{n}}",
              "Uniforme": r"f(x)=\frac{1}{b-a}", "Normale": r"f(x)=\frac{1}{\sigma\sqrt{2\pi}}e^{-\frac{(x-\mu)^2}{2\sigma^2}}",
              "Exponentielle": r"f(x)=\lambda e^{-\lambda x}", "Gamma": r"f(x)=\frac{x^{k-1}e^{-x/\theta}}{\Gamma(k)\theta^k}",
              "Weibull": r"f(x)=\frac{k}{\lambda}\left(\frac{x}{\lambda}\right)^{k-1}e^{-(x/\lambda)^k}"}[name])
    st.markdown(f"**E(X)** = {L['mean']} · **V(X)** = {L['var']}  \n**Exemple BTP.** {L['example']}")
    cols = st.columns(len(L["params"])); P = {}
    for c, (k, (lo, hi, de, stp)) in zip(cols, L["params"].items()):
        P[k] = c.slider(k, float(lo), float(hi), float(de), float(stp))
    d = L["make"](P)
    st.write(f"Valeurs numériques : E(X) = **{float(d.mean()):.4f}**, V(X) = **{float(d.var()):.4f}**")
    if L["kind"] == "discrete":
        lo, hi = int(d.ppf(0.0005)), int(d.ppf(0.9995)) + 1
        x = np.arange(max(lo, 0 if name != "Géométrique" else 1), hi + 1)
        fig = go.Figure(go.Bar(x=x, y=d.pmf(x))); fig.update_yaxes(title="P(X=k)")
    else:
        x = np.linspace(d.ppf(0.0005), d.ppf(0.9995), 400)
        fig = go.Figure(go.Scatter(x=x, y=d.pdf(x), fill="tozeroy")); fig.update_yaxes(title="f(x)")
    fig.update_layout(title=f"Loi {name}")
    st.plotly_chart(fig, use_container_width=True)
    st.subheader("Calcul de probabilité pas à pas")
    t = st.number_input("Seuil x", value=float(round(d.mean(), 2)))
    if L["kind"] == "discrete":
        st.write(f"P(X = {int(t)}) = {d.pmf(int(t)):.5f}  ·  P(X ≤ {int(t)}) = {d.cdf(int(t)):.5f}  ·  P(X > {int(t)}) = {d.sf(int(t)):.5f}")
    else:
        st.write(f"P(X ≤ {t}) = F({t}) = {d.cdf(t):.5f}  ·  P(X > {t}) = 1 − F({t}) = {d.sf(t):.5f}")
    st.divider(); st.subheader("Comparer avec des données réelles")
    if not db.list_datasets().empty:
        row, vals = pick_dataset("cmp")
        x_ = vals.value.values
        try:
            fd, fp = laws.fit_law(name, x_)
            st.write("Paramètres estimés (max. de vraisemblance) :", {k: round(float(v), 4) for k, v in fp.items()})
            fig2 = go.Figure(); fig2.add_histogram(x=x_, histnorm="probability density", name="Empirique", opacity=.6)
            xs = np.linspace(x_.min(), x_.max(), 300)
            fig2.add_scatter(x=xs, y=(fd.pdf(xs) if hasattr(fd, "pdf") else fd.pmf(np.round(xs))), name="Théorique")
            st.plotly_chart(fig2, use_container_width=True)
            for k, v in T.gof_tests(x_, fd, len(fp)).items():
                st.write(f"**{k}** : statistique = {v[0]:.4f}, p-valeur ≈ {v[1]:.4f} → " +
                         ("on ne rejette pas la loi (α=5 %)" if v[1] > .05 else "loi rejetée (α=5 %)"))
            st.caption("p-valeurs approximatives : paramètres estimés sur les mêmes données.")
        except Exception as e:
            st.warning(f"Ajustement impossible pour cette loi/ces données : {e}")

elif page == "Analyse statistique":
    st.header("Analyse statistique")
    row, vals = pick_dataset(); x = vals.value.values
    t1, t2, t3 = st.tabs(["Descriptif", "Intervalle de confiance", "Probabilités conditionnelles"])
    with t1:
        st.table(pd.Series(T.descriptive(x)).rename("valeur").to_frame())
        st.dataframe(T.frequencies(x), use_container_width=True)
    with t2:
        lvl = st.select_slider("Niveau", [0.90, 0.95, 0.99], 0.95)
        m, lo, hi, tq, se = T.mean_ci(x, lvl)
        st.write(f"x̄ = {m:.4f} ; erreur standard = s/√n = {se:.4f} ; t = {tq:.4f}")
        st.success(f"IC {int(lvl*100)} % de la moyenne : [{lo:.4f} ; {hi:.4f}]")
    with t3:
        s1 = st.number_input("Seuil A : X > ", value=float(np.median(x)))
        s2 = st.number_input("Seuil B : X < ", value=float(np.quantile(x, .75)))
        r = T.conditional_prob(vals, pd.Series(x > s1), pd.Series(x < s2))
        st.json({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
        st.caption("A et B indépendants si P(A∩B) ≈ P(A)·P(B).")

elif page == "Visualisation":
    st.header("Visualisation")
    row, vals = pick_dataset(); x = vals.value
    kind = st.selectbox("Graphique", ["Histogramme + densité", "Diagramme en barres", "Nuage de points (rang/valeur)", "Boîte à moustaches"])
    if kind.startswith("Histo"):
        fig = px.histogram(vals, x="value", nbins=st.slider("Classes", 5, 60, 20), histnorm="probability density", marginal="rug")
        xs = np.linspace(x.min(), x.max(), 300); fig.add_scatter(x=xs, y=stats.gaussian_kde(x)(xs), name="Densité (KDE)")
    elif kind.startswith("Diag"):
        f = T.frequencies(x); fig = px.bar(f, y="effectif")
    elif kind.startswith("Nuage"):
        fig = px.scatter(x=np.arange(len(x)), y=x.values, labels={"x": "rang", "y": "valeur"})
    else:
        fig = px.box(vals, y="value")
    st.plotly_chart(fig, use_container_width=True)

elif page == "Cas génie civil":
    st.header("Cas d'application BTP (calculs sur paramètres saisis)")
    case = st.selectbox("Cas", ["Résistance du béton (Normale)", "Accidents de chantier (Poisson)",
                                "Panne d'équipement (Exponentielle / Weibull)", "Contrôle d'un lot (Hypergéométrique)"])
    if case.startswith("Résist"):
        mu = st.number_input("μ (MPa)", value=30.0); s = st.number_input("σ (MPa)", value=4.0, min_value=0.1)
        fc = st.number_input("Résistance exigée (MPa)", value=25.0)
        st.success(f"P(résistance < {fc}) = {stats.norm(mu, s).cdf(fc):.4%}")
    elif case.startswith("Accid"):
        lam = st.number_input("λ (accidents/mois)", value=3.0, min_value=0.1); k = st.number_input("k", value=5, min_value=0)
        st.success(f"P(X ≥ {k}) = {stats.poisson(lam).sf(k-1):.4%}")
    elif case.startswith("Panne"):
        sh = st.number_input("Forme k (Weibull)", value=1.5, min_value=0.1); sc = st.number_input("Échelle λ (h)", value=1000.0)
        t = st.number_input("Durée de mission (h)", value=500.0)
        st.success(f"Fiabilité R({t}) = P(T > {t}) = {stats.weibull_min(sh, scale=sc).sf(t):.4%}")
    else:
        N = st.number_input("Taille du lot N", value=100, min_value=2); K = st.number_input("Défectueux K", value=10, min_value=0)
        n = st.number_input("Contrôlés n", value=10, min_value=1)
        d = stats.hypergeom(int(N), int(min(K, N)), int(min(n, N)))
        st.success(f"P(aucun défaut détecté) = {d.pmf(0):.4%} ; P(≥1 défaut) = {d.sf(0):.4%}")

elif page == "Export":
    st.header("Export")
    row, vals = pick_dataset(); x = vals.value.values
    st.download_button("⬇️ Données (CSV)", vals.to_csv(index=False).encode("utf-8"), f"jeu_{row.id}.csv", "text/csv")
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        vals.to_excel(w, sheet_name="données", index=False)
        pd.Series(T.descriptive(x)).rename("valeur").to_frame().to_excel(w, sheet_name="descriptif")
        T.frequencies(x).to_excel(w, sheet_name="fréquences")
    st.download_button("⬇️ Résultats (Excel)", buf.getvalue(), f"resultats_{row.id}.xlsx")
