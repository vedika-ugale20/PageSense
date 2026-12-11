
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="PageSense | Virtual Memory Lab",
    page_icon="🧠",
    layout="wide"
)

st.markdown("""
<style>
.stApp { background: #F5F7FB; }
.block-container { padding-top: 1.6rem; }
h1, h2, h3 { color: #172554; }
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E2E8F0;
    padding: 16px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

def fifo(refs, capacity):
    frames, queue = [], []
    hits = faults = 0
    trace = []

    for page in refs:
        evicted = None

        if page in frames:
            hits += 1
            status = "HIT"
        else:
            faults += 1
            status = "FAULT"

            if len(frames) < capacity:
                frames.append(page)
                queue.append(page)
            else:
                evicted = queue.pop(0)
                frames[frames.index(evicted)] = page
                queue.append(page)

        trace.append({
            "Page": page,
            "Status": status,
            "Frames": frames.copy(),
            "Evicted": evicted
        })

    return hits, faults, trace


def lru(refs, capacity):
    frames, last_used = [], {}
    hits = faults = 0
    trace = []

    for i, page in enumerate(refs):
        evicted = None

        if page in frames:
            hits += 1
            status = "HIT"
        else:
            faults += 1
            status = "FAULT"

            if len(frames) < capacity:
                frames.append(page)
            else:
                evicted = min(frames, key=lambda p: last_used[p])
                frames[frames.index(evicted)] = page

        last_used[page] = i

        trace.append({
            "Page": page,
            "Status": status,
            "Frames": frames.copy(),
            "Evicted": evicted
        })

    return hits, faults, trace


def optimal(refs, capacity):
    frames = []
    hits = faults = 0
    trace = []

    for i, page in enumerate(refs):
        evicted = None

        if page in frames:
            hits += 1
            status = "HIT"
        else:
            faults += 1
            status = "FAULT"

            if len(frames) < capacity:
                frames.append(page)
            else:
                future = refs[i + 1:]

                def next_use(p):
                    try:
                        return future.index(p)
                    except ValueError:
                        return float("inf")

                evicted = max(frames, key=next_use)
                frames[frames.index(evicted)] = page

        trace.append({
            "Page": page,
            "Status": status,
            "Frames": frames.copy(),
            "Evicted": evicted
        })

    return hits, faults, trace


def pagesense(refs, capacity, protection_window=None):
    """PageSense: recency-aware replacement with short-term protection.

    Pages referenced within the recent protection window are protected when
    possible. On a fault, evict the least-recently-used unprotected page; if all
    resident pages are protected, fall back to the least-recently-used page.
    The default protection window equals the frame capacity.
    """
    frames, last_used = [], {}
    hits = faults = 0
    trace = []
    if protection_window is None:
        protection_window = capacity

    for i, page in enumerate(refs):
        evicted = None
        if page in frames:
            hits += 1
            status = "HIT"
        else:
            faults += 1
            status = "FAULT"
            if len(frames) < capacity:
                frames.append(page)
            else:
                unprotected = [
                    p for p in frames
                    if i - last_used[p] > protection_window
                ]
                candidates = unprotected if unprotected else frames
                evicted = min(candidates, key=lambda p: last_used[p])
                frames[frames.index(evicted)] = page

        last_used[page] = i
        trace.append({
            "Page": page,
            "Status": status,
            "Frames": frames.copy(),
            "Evicted": evicted
        })

    return hits, faults, trace


def wsa(refs, capacity, tau=5):
    frames, last_used = [], {}
    hits = faults = 0
    trace = []

    for i, page in enumerate(refs):
        evicted = None

        if page in frames:
            hits += 1
            status = "HIT"
        else:
            faults += 1
            status = "FAULT"

            if len(frames) < capacity:
                frames.append(page)
            else:
                stale = [
                    p for p in frames
                    if i - last_used[p] >= tau
                ]
                candidates = stale if stale else frames
                evicted = min(candidates, key=lambda p: last_used[p])
                frames[frames.index(evicted)] = page

        last_used[page] = i

        trace.append({
            "Page": page,
            "Status": status,
            "Frames": frames.copy(),
            "Evicted": evicted
        })

    return hits, faults, trace


POLICIES = {
    "FIFO": fifo,
    "LRU": lru,
    "Optimal": optimal,
    "PageSense": pagesense,
    "WSA": wsa
}

WORKLOADS = {
    "Looping": ([1, 2, 3] * 13) + [1],  # 40 references; 3 distinct pages
    "Sequential": list(range(40)),
    "Random-like": [
        1, 2, 3, 1, 4, 2, 5, 1, 2, 3,
        6, 2, 1, 4, 5, 2, 3, 1, 6, 4
    ],
    "Changing phases": (
        [1, 2, 3, 1, 2, 3] * 5 +
        [7, 8, 9, 7, 8, 9] * 5
    )
}

st.title("🧠 PageSense")
st.caption("Intelligent Virtual Memory Management & Page-Replacement Analysis")

st.markdown("""
**OPERATING SYSTEMS LAB** · Interactive simulation · Reproducible experiments
""")

with st.sidebar:
    st.header("Simulation Controls")

    workload_name = st.selectbox(
        "Memory workload", list(WORKLOADS.keys())
    )

    policy_name = st.selectbox(
        "Replacement policy", list(POLICIES.keys())
    )

    capacity = st.slider(
        "Physical memory frames", 2, 8, 3
    )

    run = st.button("Run simulation", type="primary", width="stretch")

refs = WORKLOADS[workload_name]
hits, faults, trace = POLICIES[policy_name](refs, capacity)

hit_ratio = hits / len(refs) * 100 if refs else 0

st.markdown("### Performance Overview")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Page References", len(refs))
m2.metric("Page Faults", faults)
m3.metric("Page Hits", hits)
m4.metric("Hit Ratio", f"{hit_ratio:.2f}%")

st.markdown("### Memory Reference Trace")

trace_df = pd.DataFrame([
    {
        "Step": i + 1,
        "Requested Page": row["Page"],
        "Result": row["Status"],
        **{
            f"Frame {j + 1}": (
                str(row["Frames"][j])
                if j < len(row["Frames"]) else "—"
            )
            for j in range(capacity)
        },
        "Evicted Page": (
            str(row["Evicted"]) if row["Evicted"] is not None else "—"
        )
    }
    for i, row in enumerate(trace)
])

st.dataframe(
    trace_df,
    width="stretch",
    hide_index=True
)

st.markdown("### Page Fault Distribution")

status_df = pd.DataFrame({
    "Result": ["Hits", "Faults"],
    "Count": [hits, faults]
})

fig = px.bar(
    status_df,
    x="Result",
    y="Count",
    color="Result",
    color_discrete_map={
        "Hits": "#0D9488",
        "Faults": "#E76F51"
    },
    title="Memory Access Outcomes"
)

fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font_color="#172554",
    showlegend=False
)

st.plotly_chart(fig, width="stretch")

st.markdown("### Policy Comparison")

comparison_rows = []

for name, func in POLICIES.items():
    h, f, _ = func(refs, capacity)

    comparison_rows.append({
        "Algorithm": name,
        "Page Hits": h,
        "Page Faults": f,
        "Hit Ratio (%)": round(h / len(refs) * 100, 2)
    })

comparison_df = pd.DataFrame(comparison_rows).sort_values(
    "Page Faults"
)

st.dataframe(
    comparison_df,
    width="stretch",
    hide_index=True
)

comparison_fig = px.bar(
    comparison_df,
    x="Algorithm",
    y="Page Faults",
    color="Algorithm",
    title="Page Faults by Replacement Policy"
)

comparison_fig.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font_color="#172554",
    showlegend=False
)

st.plotly_chart(comparison_fig, width="stretch")

st.download_button(
    "Download reference trace CSV",
    data=trace_df.to_csv(index=False),
    file_name="pagesense_memory_trace.csv",
    mime="text/csv"
)

st.download_button(
    "Download policy comparison CSV",
    data=comparison_df.to_csv(index=False),
    file_name="pagesense_policy_comparison.csv",
    mime="text/csv"
)

st.caption(
    "PageSense is a user-space simulator. Optimal uses future reference knowledge "
    "and is included as a theoretical benchmark. PageSense and WSA are heuristics."
)
