import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"
st.set_page_config(page_title="Segment-aware recommender", layout="wide")


@st.cache_data
def load_artefacts():
    with open(DATA / "artefacts.json") as f:
        a = json.load(f)
    a["seen"] = {c: set(v) for c, v in a["seen"].items()}
    return a


@st.cache_data
def load_csv(name):
    return pd.read_csv(DATA / name)


def recommend(a, cid, k):
    seg = a["segment_of"].get(cid)
    use_global = seg is None or seg in a["fallback"]
    ranked = a["global_ranking"] if use_global else a["segment_ranking"][str(seg)]
    seen = a["seen"].get(cid, set())
    items = [i for i in ranked if i not in seen][:k]
    if len(items) < k:
        items += [i for i in a["global_ranking"] if i not in seen and i not in items][: k - len(items)]
    return seg, use_global, items


A = load_artefacts()
page = st.sidebar.radio("Page", ["Recommend", "Segments", "Evaluation"])
st.sidebar.caption(f"{len(A['segment_of']):,} customers | {A['k']} segments")

if page == "Recommend":
    st.title("Product recommendations")
    ids = sorted(A["segment_of"], key=int)
    c1, c2 = st.columns([2, 1])
    cid = c1.selectbox("Customer ID", ids, index=0)
    k = c2.slider("Number of products", 5, 20, 10)

    seg, use_global, items = recommend(A, cid, k)
    r, f, m = A["rfm"][cid]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Segment", seg)
    m2.metric("Recency (days)", r)
    m3.metric("Orders", f)
    m4.metric("Spend (£)", f"{m:,.0f}")
    if use_global:
        st.info("This segment uses the global popularity list (fallback).")

    left, right = st.columns(2)
    with left:
        st.subheader("Recommended")
        st.dataframe(pd.DataFrame({"Rank": range(1, len(items) + 1), "Stock code": items,
                                   "Description": [A["descriptions"].get(i, "") for i in items]}),
                     hide_index=True)
    with right:
        st.subheader("Bought before")
        hist = sorted(A["seen"].get(cid, []))
        st.dataframe(pd.DataFrame({"Stock code": hist, "Description": [A["descriptions"].get(i, "") for i in hist]}),
                     hide_index=True, height=380)

elif page == "Segments":
    st.title("Customer segments")
    prof = load_csv("segment_profile.csv")
    st.dataframe(prof.round({"share": 3, "monetary": 0}), hide_index=True)
    st.bar_chart(prof.set_index("segment")["customers"])
    st.subheader("Choice of k")
    idx = load_csv("validity_indices.csv")
    algo = st.selectbox("Algorithm", idx["algo"].unique())
    metric = st.selectbox("Index", ["silhouette", "davies_bouldin", "calinski_harabasz"])
    st.line_chart(idx[idx.algo == algo].set_index("k")[metric])

else:
    st.title("Evaluation")
    res = load_csv("main_results.csv")
    k = st.radio("K", sorted(res["k"].unique()), horizontal=True, index=1)
    t = res[res.k == k].drop(columns="k").set_index("method")
    st.dataframe(t.style.format("{:.4f}"))
    metric = st.selectbox("Metric", ["precision", "recall", "coverage", "gini"], index=1)
    st.bar_chart(t[metric])

    st.subheader("Significance (segment-aware vs baselines)")
    tests = load_csv("significance_tests.csv")
    st.dataframe(tests[tests.k == k].drop(columns="k"), hide_index=True)

    st.subheader("Recall@10 by segment")
    seg = load_csv("results_by_segment.csv")
    st.dataframe(seg.pivot(index=["segment", "customers"], columns="method", values="recall_10"))

    lat = load_csv("latency.csv").iloc[0]
    st.caption(f"Lookup time over {int(lat.requests)} requests: median {lat.median_ms:.3f} ms, 95th percentile {lat.p95_ms:.3f} ms")
