import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import pandas as pd
from cdlib import algorithms, evaluation, viz

# ── 載入圖形 ───────────────────────────────────────────────
G = nx.karate_club_graph()
print(f"圖形：{G.number_of_nodes()} 節點、{G.number_of_edges()} 邊\n")

# ── 社群偵測（三種演算法比較）─────────────────────────────
results = {
    "Leiden":  algorithms.leiden(G),
    "Louvain": algorithms.louvain(G),
    "Label Propagation": algorithms.label_propagation(G),
}

# ── 計算評估指標 ───────────────────────────────────────────
rows = []
for name, coms in results.items():
    mod   = evaluation.newman_girvan_modularity(G, coms).score
    cond  = evaluation.conductance(G, coms).score
    n_com = len(coms.communities)
    print(f"[{name}]  社群數: {n_com}  模組度 Q: {mod:.4f}  平均導出率: {cond:.4f}")
    rows.append({"algorithm": name, "communities": n_com, "modularity": mod, "conductance": cond})

metrics_df = pd.DataFrame(rows).set_index("algorithm")
metrics_df.to_csv("algorithm_comparison.csv")
print()

# ── 選最佳演算法（最高模組度）─────────────────────────────
best_name = metrics_df["modularity"].idxmax()
best_coms = results[best_name]
print(f"最佳演算法：{best_name}（Q = {metrics_df.loc[best_name, 'modularity']:.4f}）\n")

# ── Echo Chamber 分析 ──────────────────────────────────────
echo_rows = []
for cid, members in enumerate(best_coms.communities):
    subgraph  = G.subgraph(members)
    internal  = subgraph.number_of_edges()
    total_deg = sum(dict(G.degree(members)).values())
    external  = total_deg - 2 * internal
    isolation = internal / (internal + external) if (internal + external) > 0 else 0
    echo_rows.append({
        "community": cid,
        "size": len(members),
        "internal_edges": internal,
        "external_edges": external,
        "isolation_ratio": round(isolation, 4),
        "is_echo_chamber": isolation >= 0.6,
    })
    print(f"Community {cid}: size={len(members)}  isolation={isolation:.2f}"
          f"{'  ← Echo Chamber' if isolation >= 0.6 else ''}")

echo_df = pd.DataFrame(echo_rows).set_index("community")
echo_df.to_csv("echo_chamber_analysis.csv")
print(f"\n同溫層社群數：{echo_df['is_echo_chamber'].sum()} / {len(echo_df)}")

# ── 視覺化 ─────────────────────────────────────────────────
fig, axes = plt.subplots(1, 3, figsize=(20, 6))

# 左圖：社群著色網路圖
pos = nx.spring_layout(G, seed=42)
community_map = {}
for cid, members in enumerate(best_coms.communities):
    for node in members:
        community_map[node] = cid

n_com  = len(best_coms.communities)
cmap   = cm.get_cmap("Set2", n_com)
colors = [cmap(community_map[n]) for n in G.nodes()]
is_echo = {r["community"]: r["is_echo_chamber"] for r in echo_rows}
edges_style = ["red" if is_echo.get(community_map[u]) and is_echo.get(community_map[v]) else "#cccccc"
               for u, v in G.edges()]

nx.draw_networkx(
    G, pos, ax=axes[0],
    node_color=colors,
    node_size=300,
    with_labels=True,
    font_size=8,
    edge_color=edges_style,
)
axes[0].set_title(f"Community Detection — {best_name}\n(red edges = echo chamber)")
axes[0].axis("off")

# 中圖：演算法指標比較
x = range(len(metrics_df))
axes[1].bar([i - 0.2 for i in x], metrics_df["modularity"], width=0.4, label="Modularity Q", color="steelblue")
axes[1].bar([i + 0.2 for i in x], metrics_df["conductance"], width=0.4, label="Conductance", color="tomato")
axes[1].set_xticks(list(x))
axes[1].set_xticklabels(metrics_df.index, fontsize=9)
axes[1].set_title("Algorithm Comparison")
axes[1].set_ylabel("Score")
axes[1].legend()

# 右圖：各社群 Isolation Ratio
colors_bar = ["crimson" if v else "steelblue" for v in echo_df["is_echo_chamber"]]
axes[2].bar(echo_df.index.astype(str), echo_df["isolation_ratio"], color=colors_bar)
axes[2].axhline(0.6, color="gray", linestyle="--", linewidth=1, label="Echo Chamber threshold (0.6)")
axes[2].set_title("Isolation Ratio per Community")
axes[2].set_xlabel("Community")
axes[2].set_ylabel("Isolation Ratio")
axes[2].legend(fontsize=8)

plt.tight_layout()
plt.savefig("echo_chamber_result.png", dpi=150)
plt.show()
print("\n已儲存 algorithm_comparison.csv、echo_chamber_analysis.csv、echo_chamber_result.png")
