from pathlib import Path
from collections import deque
from graphviz import Digraph


# ==========================================
# CONFIGURATION DES COULEURS AFN
# ==========================================

THEMES = {
    "dark": {
        "background": "#111827",
        "node": "#1F2937",
        "border": "#C4B5FD",
        "text": "#F9FAFB",
        "edge": "#D1D5DB",
        "epsilon": "#9CA3AF",
        "start": "#A78BFA",
        "accept": "#34D399",
    },
    "light": {
        "background": "#FFFFFF",
        "node": "#FFFFFF",
        "border": "#374151",
        "text": "#111827",
        "edge": "#374151",
        "epsilon": "#6B7280",
        "start": "#7C3AED",
        "accept": "#16A34A",
    },
}


def _theme_colors(theme):
    theme = str(theme).lower()

    if theme not in THEMES:
        theme = "dark"

    return THEMES[theme]
def generer_image_afn(
    afn,
    nom_fichier="automate_afn",
    regex=None,
    theme="dark"
):
    """
    Génère l'image PNG de l'AFN avec Graphviz sans ouvrir de fenêtre externe
    et retourne le chemin complet du fichier généré.

    La logique originale de parcours et de numérotation des états
    est conservée. Seul le style graphique est adapté au thème.
    """

    colors = _theme_colors(theme)

    graphe = Digraph(
        comment="Automate Fini Non Déterministe (Thompson)",
        format="png",
        engine="dot"
    )

    graphe.attr(
        rankdir="LR",
        nodesep="0.35",
        ranksep="0.55",
        dpi="150",
        bgcolor=colors["background"]
    )

    # Style général des états
    graphe.attr(
        "node",
        style="filled",
        fillcolor=colors["node"],
        fontcolor=colors["text"],
        color=colors["border"],
        fontname="Arial",
        penwidth="1.5"
    )

    # Style général des transitions
    graphe.attr(
        "edge",
        fontsize="11",
        fontname="Arial",
        penwidth="1.3",
        arrowsize="0.8",
        color=colors["edge"],
        fontcolor=colors["text"]
    )

    # Titre du graphe
    if regex:
        graphe.attr(
            label=f"AFN — Expression : {regex}",
            labelloc="t",
            fontsize="13",
            fontname="Arial",
            fontcolor=colors["text"]
        )

    # ------------------------------------------
    # IDENTIFICATION DES ETATS
    # ------------------------------------------

    visites = {}
    compteur_etats = 0

    def obtenir_nom_etat(etat):
        nonlocal compteur_etats

        if etat not in visites:
            visites[etat] = f"Q{compteur_etats}"
            compteur_etats += 1

        return visites[etat]

    # ------------------------------------------
    # ETAT INITIAL
    # ------------------------------------------

    graphe.node(
        "debut",
        label="",
        shape="point",
        width="0",
        height="0",
        style="invis"
    )

    nom_start = obtenir_nom_etat(afn.start)

    graphe.edge(
        "debut",
        nom_start,
        color=colors["start"],
        penwidth="2.2"
    )

    # ------------------------------------------
    # PARCOURS DE L'AFN
    # ------------------------------------------

    file_attente = [afn.start]
    etats_traites = set()

    while file_attente:

        etat = file_attente.pop(0)

        if etat in etats_traites:
            continue

        etats_traites.add(etat)

        nom_actuel = obtenir_nom_etat(etat)

        forme = "doublecircle" if etat.is_accept else "circle"

        # Style spécifique de l'état
        couleur_bordure = (
            colors["accept"]
            if etat.is_accept
            else colors["border"]
        )

        graphe.node(
            nom_actuel,
            label=nom_actuel,
            shape=forme,
            fixedsize="true",
            width="0.65",
            height="0.65",
            fontsize="11",
            fontname="Arial",
            fontcolor=colors["text"],
            fillcolor=colors["node"],
            color=couleur_bordure,
            penwidth="2.0"
        )

        # --------------------------------------
        # TRANSITIONS
        # --------------------------------------

        for symbole, destinations in etat.transitions.items():

            etiquette = "ε" if symbole == "" else symbole

            # Couleur des transitions epsilon
            couleur_transition = (
                colors["epsilon"]
                if symbole == ""
                else colors["edge"]
            )

            for destination in destinations:

                nom_dest = obtenir_nom_etat(destination)

                graphe.edge(
                    nom_actuel,
                    nom_dest,
                    label=etiquette,
                    color=couleur_transition,
                    fontcolor=couleur_transition
                )

                if destination not in etats_traites:
                    file_attente.append(destination)

    # ------------------------------------------
    # GENERATION DU FICHIER
    # ------------------------------------------

    chemin_sortie = graphe.render(
        nom_fichier,
        view=False,
        cleanup=True
    )

    return str(Path(chemin_sortie).resolve())
# ============================================================
# GÉNÉRATION AFD
# ============================================================

from pathlib import Path
from collections import deque
from graphviz import Digraph


# ============================================================
# GENERATION AFD
# ============================================================

def generer_image_afd(
    afd,
    nom_fichier="automate_afd",
    regex=None,
    theme="dark"
):
    """
    Génère l'image PNG d'un AFD avec Graphviz.

    Paramètres :
        afd : dictionnaire représentant l'AFD
        nom_fichier : nom du fichier de sortie
        regex : expression régulière associée
        theme : dark ou light

    Retour :
        chemin complet du fichier PNG généré.
    """

    # ------------------------------------------
    # VALIDATION
    # ------------------------------------------

    if afd is None:
        raise ValueError("AFD inexistant.")

    if not isinstance(afd, dict):
        raise TypeError("L'AFD doit être un dictionnaire.")

    if not all(
        key in afd
        for key in ("initial", "finaux", "transitions")
    ):
        raise ValueError("Structure de l'AFD invalide.")

    colors = _theme_colors(theme)

    transitions = afd["transitions"]
    initial = afd["initial"]
    finals = afd["finaux"]

    # ------------------------------------------
    # IDENTIFICATION DES ETATS
    # ------------------------------------------

    mapping = {}

    queue = deque([initial])

    while queue:

        state = queue.popleft()

        if state in mapping:
            continue

        mapping[state] = f"D{len(mapping)}"

        # Recherche des transitions partant de cet état
        for (source, symbol), destination in transitions.items():

            if source != state:
                continue

            if destination not in mapping:
                queue.append(destination)

    # ------------------------------------------
    # CREATION DU GRAPHE
    # ------------------------------------------

    graph = Digraph(
        name="AFD",
        format="png",
        engine="dot"
    )

    graph.attr(
        rankdir="LR",
        nodesep="0.55",
        ranksep="0.70",
        dpi="160",
        bgcolor=colors["background"],
        pad="0.35"
    )

    # Style général des états
    graph.attr(
        "node",
        shape="circle",
        style="filled",
        fillcolor=colors["node"],
        color=colors["border"],
        fontcolor=colors["text"],
        fontname="Arial",
        penwidth="2",
        width="0.85",
        height="0.85"
    )

    # Style général des transitions
    graph.attr(
        "edge",
        fontcolor=colors["text"],
        color=colors["edge"],
        fontname="Arial",
        fontsize="12",
        penwidth="1.6",
        arrowsize="0.8"
    )

    # ------------------------------------------
    # TITRE
    # ------------------------------------------

    if regex:

        graph.attr(
            label=f"AFD — {regex}",
            labelloc="t",
            fontcolor=colors["text"],
            fontsize="16",
            fontname="Arial"
        )

    # ------------------------------------------
    # ETAT INITIAL
    # ------------------------------------------

    graph.node(
        "start",
        label="",
        shape="point",
        style="filled",
        fillcolor=colors["start"],
        color=colors["start"],
        width="0.12"
    )

    graph.edge(
        "start",
        mapping[initial],
        color=colors["start"],
        penwidth="2.5"
    )

    # ------------------------------------------
    # ETATS
    # ------------------------------------------

    for state, label in mapping.items():

        is_accept = state in finals

        graph.node(
            label,
            label=label,
            shape="doublecircle" if is_accept else "circle",
            style="filled",
            fillcolor=colors["node"],
            color=colors["accept"] if is_accept else colors["border"],
            fontcolor=colors["text"],
            penwidth="2.2"
        )

    # ------------------------------------------
    # TRANSITIONS
    # ------------------------------------------

    for (source, symbol), destination in transitions.items():

        source_name = mapping[source]
        target_name = mapping[destination]

        graph.edge(
            source_name,
            target_name,
            label=str(symbol),
            color=colors["edge"],
            fontcolor=colors["text"],
            penwidth="1.6"
        )

    # ------------------------------------------
    # GENERATION DU PNG
    # ------------------------------------------

    chemin_sortie = graph.render(
        filename=nom_fichier,
        view=False,
        cleanup=True
    )

    return str(Path(chemin_sortie).resolve())