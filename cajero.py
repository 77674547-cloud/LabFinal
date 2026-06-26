import sys, matplotlib.pyplot as plt, networkx as nx
from matplotlib.patches import FancyArrowPatch

states = {"q0","q1","q2","q3","q4","q5","q6","q7"}
alphabet = {"a","b","c","d"}

delta = {
    ("q0","a"):"q1",
    ("q0","b"):"q0",

    ("q1","a"):"q2",
    ("q1","d"):"q7",

    ("q2","a"):"q4",
    ("q2","b"):"q3",
    ("q2","d"):"q7",

    ("q3","a"):"q4",
    ("q3","b"):"q5",
    ("q3","d"):"q7",

    ("q4","a"):"q6",
    ("q4","c"):"q4",

    ("q5","a"):"q6",
    ("q5","d"):"q7",

    ("q6","a"):"q4",
    ("q6","d"):"q7",
}

q0, F = "q0", {"q7"}

pos = {
    "q0": (0.0, 1.0),
    "q1": (1.4, 1.0),
    "q2": (2.7, 1.7),
    "q3": (2.7, 0.55),
    "q4": (4.0, 1.4),
    "q5": (2.7, -0.7),
    "q6": (4.0, -0.05),
    "q7": (1.4, -1.4),
}

labels = {
    "q0": "q0\nInicio",
    "q1": "q1\nInsertar\ntarjeta",
    "q2": "q2\nPIN 1er\nintento",
    "q3": "q3\nPIN 2do\nintento",
    "q4": "q4\nSeleccionar\noperación",
    "q5": "q5\nTarjeta\nbloqueada",
    "q6": "q6\nEjecutar\noperación",
    "q7": "q7\nFin / retirar\ntarjeta",
}

colors = {
    "q0": "#e8e6df",
    "q1": "#bcd9f0",
    "q2": "#bcd9f0",
    "q3": "#bcd9f0",
    "q4": "#d9c9ef",
    "q5": "#f3c6c6",
    "q6": "#c3ecd9",
    "q7": "#cfe8b8",
}

# === Simulación ===
def run(s):
    q, steps = q0, [q0]
    for i, ch in enumerate(s):
        if (q, ch) not in delta:
            raise ValueError(f"Sin transición desde {q} con '{ch}' en pos {i}")
        q = delta[(q, ch)]
        steps.append(q)
    return steps, steps[-1] in F

# === Grafo ===
G = nx.MultiDiGraph()
G.add_nodes_from(states)
for (q, a), p in delta.items():
    G.add_edge(q, p, key=a, label=a)

def _mid(p1, p2, o=0.12):
    (x1, y1), (x2, y2) = p1, p2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    nx_, ny_ = -dy, dx
    L = (nx_**2 + ny_**2) ** 0.5 or 1
    return mx + o * nx_ / L, my + o * ny_ / L

def draw_step(current, idx, sym=None):
    plt.clf()
    nodes = list(G.nodes())

    nx.draw_networkx_nodes(
        G, pos, nodelist=nodes,
        node_size=[2600 if n == current else 2200 for n in nodes],
        node_color=[colors[n] for n in nodes],
        linewidths=[3 if n in F else 1.4 for n in nodes],
        edgecolors=["#333333" if n == current else "#666666" for n in nodes],
    )
    nx.draw_networkx_labels(G, pos, labels={n: labels[n] for n in nodes}, font_size=8)

    seen = {}
    for u, v, k, d in G.edges(keys=True, data=True):
        sym_label = d['label']
        is_d = (sym_label == "d")
        style = dict(
            color="red" if is_d else "#555555",
            linestyle=(0, (4, 3)) if is_d else "solid",
            alpha=0.85 if is_d else 1.0,
        )

        if u == v:
            # self-loop: dirección personalizada por nodo para imitar la imagen
            x, y = pos[u]
            if u == "q4":
                # loop hacia la derecha, como en la imagen
                p1, p2 = (x + 0.26, y + 0.13), (x + 0.26, y - 0.13)
                tx, ty = x + 0.50, y
            else:
                # loop hacia arriba (q0 'b')
                p1, p2 = (x - 0.16, y + 0.24), (x + 0.16, y + 0.24)
                tx, ty = x, y + 0.52
            patch = FancyArrowPatch(
                p1, p2,
                connectionstyle="arc3,rad=1.6",
                arrowstyle='-|>', mutation_scale=14,
                color=style["color"], linestyle=style["linestyle"], linewidth=1.6,
            )
            plt.gca().add_patch(patch)
            plt.text(tx, ty, sym_label, fontsize=10, ha='center', color=style["color"])
            continue

        i = seen.get((u, v), 0)
        seen[(u, v)] = i + 1
        rad = 0.15 if i % 2 == 0 else -0.15
        # más curvatura si hay arista de vuelta (par u,v / v,u) para que no se superpongan
        if G.has_edge(v, u):
            rad = 0.22 if i % 2 == 0 else -0.22
        # la arista q5->q6 'a' es prácticamente horizontal y queda muy cerca
        # de las líneas rojas 'd' que pasan por debajo; curvarla hacia arriba.
        if {u, v} == {"q5", "q6"} and sym_label == "a":
            rad = 0.35

        patch = FancyArrowPatch(
            pos[u], pos[v],
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle='-|>', mutation_scale=16,
            color=style["color"], linestyle=style["linestyle"], linewidth=1.6,
            shrinkA=22, shrinkB=22,
        )
        plt.gca().add_patch(patch)

        offset = 0.18 if i % 2 == 0 else -0.18
        if {u, v} == {"q5", "q6"} and sym_label == "a":
            offset = 0.30
        lx, ly = _mid(pos[u], pos[v], offset)
        plt.text(lx, ly, sym_label, fontsize=10, ha='center', va='center', color=style["color"])

    plt.axis('off')
    plt.title(f"Paso {idx}: {current}" + (f" | '{sym}'" if sym else ""))
    plt.xlim(-0.8, 5.0)
    plt.ylim(-2.2, 2.5)
    plt.pause(1.0)

# === core/main ===
if __name__ == '__main__':
    s = sys.argv[1] if len(sys.argv) > 1 else input("Cadena (a/b/c/d): ").strip()
    try:
        steps, ok = run(s)
        print("ACEPTA" if ok else "RECHAZA", f"(estado final: {steps[-1]})")
        plt.ion()
        draw_step(steps[0], 0)
        for i, ch in enumerate(s, 1):
            draw_step(steps[i], i, ch)
        plt.ioff()
        plt.show()
    except Exception as e:
        print("RECHAZA:", e)