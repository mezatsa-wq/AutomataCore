from pathlib import Path
from collections import deque
from uuid import uuid4

from graphviz import Digraph

from PySide6.QtCore import Signal, Qt, QTimer
from PySide6.QtGui import QPixmap

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QTabWidget,
    QTextEdit,
    QComboBox,
    QSizePolicy,
    QScrollArea,
)


class WorkbenchPage(QWidget):

    # =========================================================
    # SIGNAUX
    # =========================================================

    construct_requested = Signal(str, str)
    automaton_selected = Signal(str)
    word_test_requested = Signal(str)

    # =========================================================
    # INITIALISATION
    # =========================================================

    def __init__(self, compiler_fn=None, afd_graph_fn=None):

        super().__init__()

        self.compiler_fn = compiler_fn
        self.afd_graph_fn = afd_graph_fn

        self.current_afn = None
        self.current_afd = None
        self.current_regex = ""

        self.current_graph_pixmap = None
        self.current_automaton_type = "AFN"
        self.current_trace = []

        self.zoom_factor = 1.0

        # Gestion de la coloration
        self.images_colorees = []
        self.indice_coloration = 0

        # Mot envoyé au contrôleur
        self.mot_en_attente = None

        # Temporisateur de l'animation
        self.timer_coloration = QTimer(self)

        self.timer_coloration.setInterval(1000)

        self.timer_coloration.timeout.connect(
            self.afficher_etape_suivante
        )

        self.setup_ui()
        self.connect_signals()

    # =========================================================
    # INTERFACE PRINCIPALE
    # =========================================================

    def setup_ui(self):

        # LAYOUT PRINCIPAL

        page_layout = QVBoxLayout(self)

        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.setSpacing(0)

        # SCROLL GLOBAL

        self.page_scroll = QScrollArea()

        self.page_scroll.setWidgetResizable(True)

        self.page_scroll.setFrameShape(
            QFrame.Shape.NoFrame
        )

        self.page_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.page_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        page_layout.addWidget(self.page_scroll)

        # CONTENU

        self.content_widget = QWidget()

        main_layout = QVBoxLayout(self.content_widget)

        main_layout.setContentsMargins(
            24, 24, 24, 30
        )

        main_layout.setSpacing(24)

        self.page_scroll.setWidget(
            self.content_widget
        )

        # =====================================================
        # EN-TÊTE
        # =====================================================

        header_layout = QHBoxLayout()
        header_layout.setSpacing(20)

        title_layout = QVBoxLayout()
        title_layout.setSpacing(8)

        self.title_label = QLabel(
            "Atelier Automates"
        )

        self.title_label.setObjectName(
            "pageTitle"
        )

        self.subtitle_label = QLabel(
            "Construisez, visualisez et testez vos automates."
        )

        self.subtitle_label.setObjectName(
            "mutedText"
        )

        self.subtitle_label.setWordWrap(True)

        title_layout.addWidget(
            self.title_label
        )

        title_layout.addWidget(
            self.subtitle_label
        )

        header_layout.addLayout(
            title_layout, 1
        )

        self.status_label = QLabel(
            "En attente d'une expression"
        )

        self.status_label.setObjectName(
            "statusBadge"
        )

        self.status_label.setWordWrap(True)

        header_layout.addWidget(
            self.status_label,
            0,
            Qt.AlignmentFlag.AlignRight
        )

        main_layout.addLayout(
            header_layout
        )

        # =====================================================
        # CARTE DES ENTRÉES
        # =====================================================

        input_card = QFrame()

        input_card.setObjectName(
            "contentCard"
        )

        input_layout = QVBoxLayout(input_card)

        input_layout.setContentsMargins(
            22, 22, 22, 22
        )

        input_layout.setSpacing(18)

        input_title = QLabel(
            "Définir votre expression"
        )

        input_title.setObjectName(
            "sectionTitle"
        )

        input_layout.addWidget(
            input_title
        )

        fields_layout = QGridLayout()

        fields_layout.setHorizontalSpacing(24)
        fields_layout.setVerticalSpacing(12)

        fields_layout.setColumnStretch(0, 1)
        fields_layout.setColumnStretch(1, 1)

        self.alphabet_label = QLabel(
            "Alphabet"
        )

        self.expression_label = QLabel(
            "Expression régulière"
        )

        self.alphabet_input = QLineEdit()

        self.alphabet_input.setPlaceholderText(
            "Exemple : a, b, c"
        )

        self.alphabet_input.setMinimumHeight(50)

        self.expression_input = QLineEdit()

        self.expression_input.setPlaceholderText(
            "Exemple : (a|b)*c"
        )

        self.expression_input.setMinimumHeight(50)

        fields_layout.addWidget(
            self.alphabet_label, 0, 0
        )

        fields_layout.addWidget(
            self.expression_label, 0, 1
        )

        fields_layout.addWidget(
            self.alphabet_input, 1, 0
        )

        fields_layout.addWidget(
            self.expression_input, 1, 1
        )

        input_layout.addLayout(
            fields_layout
        )

        self.construct_button = QPushButton(
            "Construire les automates"
        )

        self.construct_button.setObjectName(
            "primaryButton"
        )

        self.construct_button.setMinimumHeight(52)

        input_layout.addWidget(
            self.construct_button
        )

        main_layout.addWidget(
            input_card
        )

        # =====================================================
        # TITRE DES RÉSULTATS ET SÉLECTEUR
        # =====================================================

        result_header = QHBoxLayout()
        result_header.setSpacing(15)

        self.result_title = QLabel(
            "Résultat de la construction"
        )

        self.result_title.setObjectName(
            "sectionTitle"
        )

        result_header.addWidget(
            self.result_title
        )

        result_header.addStretch()

        selector_layout = QHBoxLayout()
        selector_layout.setSpacing(10)

        selector_label = QLabel(
            "Automate :"
        )

        self.automaton_selector = QComboBox()

        self.automaton_selector.addItems(
            ["AFN", "AFD"]
        )

        self.automaton_selector.setMinimumWidth(110)
        self.automaton_selector.setMinimumHeight(42)
        self.automaton_selector.setEnabled(False)

        selector_layout.addWidget(
            selector_label
        )

        selector_layout.addWidget(
            self.automaton_selector
        )

        result_header.addLayout(
            selector_layout
        )

        main_layout.addLayout(
            result_header
        )

        # =====================================================
        # ONGLETS DES RÉSULTATS
        # =====================================================

        self.result_tabs = QTabWidget()

        self.result_tabs.setObjectName(
            "resultTabs"
        )

        self.result_tabs.setMinimumHeight(650)

        # =====================================================
        # ONGLET VISUALISATION
        # =====================================================

        self.graph_tab = QWidget()

        graph_layout = QVBoxLayout(
            self.graph_tab
        )

        graph_layout.setContentsMargins(
            14, 14, 14, 14
        )

        graph_layout.setSpacing(15)

        # CONTRÔLES DU ZOOM

        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(10)

        self.zoom_out_button = QPushButton("−")
        self.zoom_out_button.setMinimumSize(48, 42)

        self.zoom_in_button = QPushButton("+")
        self.zoom_in_button.setMinimumSize(48, 42)

        self.fit_button = QPushButton(
            "Ajuster à la fenêtre"
        )

        self.fit_button.setMinimumHeight(42)

        self.zoom_label = QLabel("100 %")

        controls_layout.addWidget(
            self.zoom_out_button
        )

        controls_layout.addWidget(
            self.zoom_in_button
        )

        controls_layout.addWidget(
            self.fit_button
        )

        controls_layout.addStretch()

        controls_layout.addWidget(
            self.zoom_label
        )

        graph_layout.addLayout(
            controls_layout
        )

        # SCROLL DU GRAPHE

        self.graph_scroll = QScrollArea()

        self.graph_scroll.setWidgetResizable(False)

        self.graph_scroll.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.graph_scroll.setMinimumHeight(560)

        self.graph_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.graph_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.graph_scroll.setFrameShape(
            QFrame.Shape.StyledPanel
        )

        self.graph_message = QLabel(
            "Le dessin de l'automate apparaîtra ici "
            "après la construction."
        )

        self.graph_message.setObjectName(
            "graphPlaceholder"
        )

        self.graph_message.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.graph_message.setMinimumSize(
            1000, 600
        )

        self.graph_message.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        self.graph_scroll.setWidget(
            self.graph_message
        )

        graph_layout.addWidget(
            self.graph_scroll, 1
        )

        # =====================================================
        # ONGLET TRANSITIONS
        # =====================================================

        self.transitions_tab = QWidget()

        transitions_layout = QVBoxLayout(
            self.transitions_tab
        )

        transitions_layout.setContentsMargins(
            15, 15, 15, 15
        )

        self.transitions_output = QTextEdit()

        self.transitions_output.setReadOnly(True)

        self.transitions_output.setMinimumHeight(500)

        self.transitions_output.setPlaceholderText(
            "Les transitions apparaîtront ici."
        )

        transitions_layout.addWidget(
            self.transitions_output
        )

        # =====================================================
        # ONGLET ANALYSE
        # =====================================================

        self.analysis_tab = QWidget()

        analysis_layout = QVBoxLayout(
            self.analysis_tab
        )

        analysis_layout.setContentsMargins(
            15, 15, 15, 15
        )

        self.analysis_output = QTextEdit()

        self.analysis_output.setReadOnly(True)

        self.analysis_output.setMinimumHeight(500)

        self.analysis_output.setPlaceholderText(
            "L'analyse apparaîtra ici."
        )

        analysis_layout.addWidget(
            self.analysis_output
        )

        # AJOUT DES ONGLETS

        self.result_tabs.addTab(
            self.graph_tab,
            "Visualisation"
        )

        self.result_tabs.addTab(
            self.transitions_tab,
            "Transitions"
        )

        self.result_tabs.addTab(
            self.analysis_tab,
            "Analyse"
        )

        main_layout.addWidget(
            self.result_tabs
        )

        # =====================================================
        # RECONNAISSANCE
        # =====================================================

        simulation_card = QFrame()

        simulation_card.setObjectName(
            "contentCard"
        )

        simulation_layout = QVBoxLayout(
            simulation_card
        )

        simulation_layout.setContentsMargins(
            22, 22, 22, 22
        )

        simulation_layout.setSpacing(16)

        self.simulation_title = QLabel(
            "Reconnaissance des mots"
        )

        self.simulation_title.setObjectName(
            "sectionTitle"
        )

        simulation_layout.addWidget(
            self.simulation_title
        )

        # CHAMP ET BOUTON

        word_layout = QHBoxLayout()
        word_layout.setSpacing(15)

        self.word_input = QLineEdit()

        self.word_input.setPlaceholderText(
            "Entrez le mot à tester..."
        )

        self.word_input.setMinimumHeight(50)
        self.word_input.setEnabled(False)

        self.test_button = QPushButton(
            "Tester le mot"
        )

        self.test_button.setMinimumHeight(50)
        self.test_button.setEnabled(False)

        word_layout.addWidget(
            self.word_input, 1
        )

        word_layout.addWidget(
            self.test_button
        )

        simulation_layout.addLayout(
            word_layout
        )

        # RÉSULTAT

        self.recognition_result = QLabel(
            "Construisez d'abord un automate."
        )

        self.recognition_result.setObjectName(
            "mutedText"
        )

        self.recognition_result.setWordWrap(True)

        simulation_layout.addWidget(
            self.recognition_result
        )

        # TRACE

        trace_title = QLabel(
            "Détail du parcours"
        )

        trace_title.setObjectName(
            "sectionTitle"
        )

        simulation_layout.addWidget(
            trace_title
        )

        self.trace_output = QTextEdit()

        self.trace_output.setReadOnly(True)

        self.trace_output.setMinimumHeight(200)

        self.trace_output.setMaximumHeight(350)

        self.trace_output.setPlaceholderText(
            "Le parcours de reconnaissance apparaîtra ici."
        )

        simulation_layout.addWidget(
            self.trace_output
        )

        main_layout.addWidget(
            simulation_card
        )

        # =====================================================
        # ERREURS
        # =====================================================

        self.error_label = QLabel()

        self.error_label.setObjectName(
            "errorMessage"
        )

        self.error_label.setWordWrap(True)

        main_layout.addWidget(
            self.error_label
        )

        main_layout.addSpacing(20)

    # =========================================================
    # CONNEXION DES SIGNAUX
    # =========================================================

    def connect_signals(self):

        self.construct_button.clicked.connect(
            self.request_construction
        )

        self.automaton_selector.currentTextChanged.connect(
            self.select_automaton
        )

        self.test_button.clicked.connect(
            self.request_word_test
        )

        self.word_input.returnPressed.connect(
            self.request_word_test
        )

        self.zoom_in_button.clicked.connect(
            self.zoom_in
        )

        self.zoom_out_button.clicked.connect(
            self.zoom_out
        )

        self.fit_button.clicked.connect(
            self.fit_graph
        )

    # =========================================================
    # DEMANDE DE CONSTRUCTION
    # =========================================================

    def request_construction(self):

        alphabet = self.alphabet_input.text().strip()
        expression = self.expression_input.text().strip()

        if not alphabet:

            self.show_error(
                "Veuillez saisir un alphabet."
            )
            return

        if not expression:

            self.show_error(
                "Veuillez saisir une expression régulière."
            )
            return

        self.clear_results()

        self.current_regex = expression

        self.status_label.setText(
            "Construction en cours..."
        )

        self.construct_button.setEnabled(False)

        self.construct_requested.emit(
            alphabet,
            expression
        )

    # =========================================================
    # SÉLECTION AFN / AFD
    # =========================================================

    def select_automaton(self, automaton_type):

        # Arrêter l'animation en cours
        self.arreter_coloration()

        self.current_automaton_type = automaton_type

        self.current_trace = []

        self.automaton_selected.emit(
            automaton_type
        )

    # =========================================================
    # DEMANDE DE RECONNAISSANCE
    # =========================================================

    def request_word_test(self):

        word = self.word_input.text()

        if not word:

            self.show_error(
                "Veuillez saisir un mot."
            )
            return

        # Arrêter l'animation précédente
        self.arreter_coloration()

        self.error_label.clear()
        self.trace_output.clear()

        # Conserver le mot réellement testé
        self.mot_en_attente = word

        # Le contrôleur effectue son traitement habituel
        self.word_test_requested.emit(word)

    # =========================================================
    # STOCKAGE DES AUTOMATES
    # =========================================================

    def set_automata(
        self,
        afn=None,
        afd=None,
        regex=None
    ):

        if afn is not None:
            self.current_afn = afn

        if afd is not None:
            self.current_afd = afd

        if regex is not None:
            self.current_regex = regex

    # =========================================================
    # SUCCÈS DE LA CONSTRUCTION
    # =========================================================

    def construction_succeeded(self):

        self.status_label.setText(
            "Automates construits"
        )

        self.construct_button.setEnabled(True)
        self.automaton_selector.setEnabled(True)

        self.word_input.setEnabled(True)
        self.test_button.setEnabled(True)

        self.automaton_selector.blockSignals(True)

        self.automaton_selector.setCurrentText("AFN")

        self.automaton_selector.blockSignals(False)

        self.current_automaton_type = "AFN"

    # =========================================================
    # ÉCHEC DE LA CONSTRUCTION
    # =========================================================

    def construction_failed(self, message):

        self.status_label.setText(
            "Échec de la construction"
        )

        self.construct_button.setEnabled(True)

        self.automaton_selector.setEnabled(False)
        self.word_input.setEnabled(False)
        self.test_button.setEnabled(False)

        self.show_error(message)

    # =========================================================
    # AFFICHAGE D'UN MESSAGE DANS LE GRAPHE
    # =========================================================

    def display_graph_message(self, message):

        self.current_graph_pixmap = None

        self.graph_message.clear()

        self.graph_message.setPixmap(
            QPixmap()
        )

        self.graph_message.setText(
            message
        )

        self.graph_message.resize(
            1000, 600
        )

    # =========================================================
    # AFFICHAGE DES TRANSITIONS
    # =========================================================

    def display_transitions(self, transitions):

        self.transitions_output.setPlainText(
            str(transitions)
        )

    # =========================================================
    # AFFICHAGE DE L'ANALYSE
    # =========================================================

    def display_analysis(self, message):

        self.analysis_output.setPlainText(
            str(message)
        )

    # =========================================================
    # AFFICHAGE DU RÉSULTAT DE RECONNAISSANCE
    # =========================================================

    def display_recognition(self, result):

        # Arrêter une ancienne animation
        self.arreter_coloration()

        self.error_label.clear()

        # Résultat reçu du contrôleur
        self.current_trace = (
            getattr(result, "trace", None) or []
        )

        accepte_initial = bool(
            getattr(result, "accepted", False)
        )

        if accepte_initial:

            self.recognition_result.setText(
                "✓ Mot accepté par l'automate."
            )

        else:

            self.recognition_result.setText(
                "✗ Mot rejeté par l'automate."
            )

        # =====================================================
        # AFFICHAGE DU PARCOURS INITIAL
        # =====================================================

        lignes = []

        for element in self.current_trace:

            if not isinstance(element, dict):

                lignes.append(str(element))
                continue

            position = element.get(
                "position", "?"
            )

            symbole = element.get(
                "symbole", "?"
            )

            depart = element.get(
                "depart", "?"
            )

            arrivee = element.get(
                "arrivee", "?"
            )

            lignes.append(
                f"Position {position} : "
                f"{symbole} | "
                f"{depart} → {arrivee}"
            )

        if not lignes:

            lignes.append(
                "Aucune transition parcourue."
            )

        message = getattr(
            result, "message", None
        )

        if message:

            lignes.append("")
            lignes.append(str(message))

        self.trace_output.setPlainText(
            "\n".join(lignes)
        )

        # =====================================================
        # SI LE MOT EST REJETÉ
        # =====================================================

        if not accepte_initial:

            self.mot_en_attente = None
            return

        # =====================================================
        # VÉRIFICATION DE L'AFD
        # =====================================================

        if self.current_afd is None:

            self.show_error(
                "Coloration impossible : "
                "aucun AFD disponible."
            )

            self.mot_en_attente = None
            return

        if self.mot_en_attente is None:

            self.show_error(
                "Coloration impossible : "
                "mot testé non mémorisé."
            )

            return

        mot = self.mot_en_attente

        self.mot_en_attente = None

        # =====================================================
        # CONSTRUCTION ET COLORATION DE L'AFD MINIMAL
        # =====================================================

        try:

            resultat = self.reconnaitre_et_colorier(
                self.current_afd,
                mot
            )

            if not resultat["accepte"]:

                self.show_error(
                    "Le résultat du contrôleur ne correspond "
                    "pas à celui de l'AFD : "
                    + resultat["message"]
                )

                return

            # Récupérer le nouveau parcours
            self.current_trace = resultat["parcours"]

            # Afficher les états du nouvel AFD
            lignes = [
                "Parcours sur l'AFD minimal :",
                ""
            ]

            for etape in self.current_trace:

                lignes.append(
                    f"Position {etape['position']} : "
                    f"{etape['depart']} "
                    f"--{etape['symbole']}--> "
                    f"{etape['arrivee']}"
                )

            if not self.current_trace:

                lignes.append(
                    "Mot vide : aucune transition parcourue."
                )

            lignes.append("")
            lignes.append("✓ Mot accepté.")

            self.trace_output.setPlainText(
                "\n".join(lignes)
            )

            # Récupérer les images Graphviz
            self.images_colorees = resultat["images"]

            # Démarrer l'affichage progressif
            self.lancer_coloration()

        except Exception as erreur:

            self.show_error(
                f"Erreur pendant la coloration : {erreur}"
            )

    # =========================================================
    # RECONNAISSANCE + MINIMISATION + COLORATION
    # =========================================================

    def reconnaitre_et_colorier(self, afd, mot):

        """
        Fonction compatible avec afn_vers_afd().

        Les états de l'AFD initial peuvent être des
        frozenset contenant des objets State.

        Si le mot est accepté :
            1. Compléter l'AFD.
            2. Supprimer les états inaccessibles.
            3. Minimiser l'AFD.
            4. Reconnaître le mot sur l'AFD minimal.
            5. Générer les images colorées avec Graphviz.

        L'AFD d'origine n'est pas modifié.
        """

        # =====================================================
        # 1. DONNÉES DE L'AFD INITIAL
        # =====================================================

        alphabet = set(afd["alphabet"])

        initial = afd["initial"]

        finaux = set(afd["finaux"])

        transitions = dict(
            afd["transitions"]
        )

        # =====================================================
        # 2. VÉRIFICATION DU MOT
        # =====================================================

        for symbole in mot:

            if symbole not in alphabet:

                return {
                    "statut": "ERREUR_ALPHABET",
                    "accepte": False,
                    "message": (
                        f"Symbole interdit : {symbole}"
                    ),
                    "afd_minimal": None,
                    "parcours": [],
                    "images": []
                }

        # =====================================================
        # 3. RECONNAISSANCE SUR L'AFD INITIAL
        # =====================================================

        courant = initial

        for symbole in mot:

            cle = (
                courant,
                symbole
            )

            if cle not in transitions:

                return {
                    "statut": "REJETE",
                    "accepte": False,
                    "message": "Transition absente",
                    "afd_minimal": None,
                    "parcours": [],
                    "images": []
                }

            courant = transitions[cle]

        if courant not in finaux:

            return {
                "statut": "REJETE",
                "accepte": False,
                "message": "Mot rejeté",
                "afd_minimal": None,
                "parcours": [],
                "images": []
            }

        # =====================================================
        # 4. RÉCUPÉRATION DES ÉTATS
        # =====================================================

        etats = {initial}

        etats.update(finaux)

        for (depart, symbole), arrivee in (
            transitions.items()
        ):

            etats.add(depart)
            etats.add(arrivee)

        # =====================================================
        # 5. COMPLÉTION DE L'AFD
        # =====================================================

        manque = any(
            (etat, symbole) not in transitions
            for etat in etats
            for symbole in alphabet
        )

        if manque:

            # État puits distinct des frozenset
            puits = object()

            etats.add(puits)

            for symbole in alphabet:

                transitions[
                    (puits, symbole)
                ] = puits

            for etat in etats:

                for symbole in alphabet:

                    transitions.setdefault(
                        (etat, symbole),
                        puits
                    )

        # =====================================================
        # 6. SUPPRESSION DES ÉTATS INACCESSIBLES
        # =====================================================

        accessibles = {initial}

        attente = [initial]

        while attente:

            etat = attente.pop()

            for symbole in alphabet:

                suivant = transitions[
                    (etat, symbole)
                ]

                if suivant not in accessibles:

                    accessibles.add(suivant)
                    attente.append(suivant)

        etats = accessibles

        finaux = finaux & etats

        # =====================================================
        # 7. MINIMISATION PAR RAFFINEMENT
        # =====================================================

        partitions = []

        if finaux:

            partitions.append(
                finaux
            )

        non_finaux = etats - finaux

        if non_finaux:

            partitions.append(
                non_finaux
            )

        symboles = sorted(
            alphabet,
            key=str
        )

        while True:

            nouvelles_partitions = []

            for groupe in partitions:

                sous_groupes = {}

                for etat in groupe:

                    signature = tuple(

                        next(
                            i
                            for i, bloc in enumerate(
                                partitions
                            )
                            if transitions[
                                (etat, symbole)
                            ] in bloc
                        )

                        for symbole in symboles
                    )

                    sous_groupes.setdefault(
                        signature,
                        set()
                    ).add(etat)

                nouvelles_partitions.extend(
                    sous_groupes.values()
                )

            if len(nouvelles_partitions) == len(partitions):

                partitions = nouvelles_partitions
                break

            partitions = nouvelles_partitions

        # =====================================================
        # 8. CONSTRUCTION DE L'AFD MINIMAL
        # =====================================================

        # Associer chaque état à sa partition

        bloc_de = {}

        for index, groupe in enumerate(partitions):

            for etat in groupe:

                bloc_de[etat] = index

        # Numérotation depuis l'état initial

        initial_bloc = bloc_de[initial]

        file_blocs = deque(
            [initial_bloc]
        )

        ordre = [initial_bloc]

        vus_blocs = {initial_bloc}

        while file_blocs:

            index = file_blocs.popleft()

            representant = next(
                iter(partitions[index])
            )

            for symbole in symboles:

                destination = bloc_de[
                    transitions[
                        (representant, symbole)
                    ]
                ]

                if destination not in vus_blocs:

                    vus_blocs.add(destination)
                    ordre.append(destination)

                    file_blocs.append(destination)

        # Donner des noms M0, M1, M2...

        nom_bloc = {}

        for numero, index in enumerate(ordre):

            nom_bloc[index] = f"M{numero}"

        correspondance = {}

        for etat, index in bloc_de.items():

            correspondance[etat] = nom_bloc[index]

        nouveaux_etats = set(
            nom_bloc.values()
        )

        nouvel_initial = correspondance[
            initial
        ]

        nouveaux_finaux = {
            correspondance[etat]
            for etat in finaux
        }

        nouvelles_transitions = {}

        for index in ordre:

            representant = next(
                iter(partitions[index])
            )

            depart = nom_bloc[index]

            for symbole in symboles:

                arrivee = transitions[
                    (representant, symbole)
                ]

                nouvelles_transitions[
                    (depart, symbole)
                ] = correspondance[arrivee]

        afd_minimal = {
            "etats": nouveaux_etats,
            "alphabet": alphabet,
            "initial": nouvel_initial,
            "finaux": nouveaux_finaux,
            "transitions": nouvelles_transitions
        }

        # =====================================================
        # 9. RECONNAISSANCE SUR L'AFD MINIMAL
        # =====================================================

        parcours = []

        courant = nouvel_initial

        for position, symbole in enumerate(mot):

            suivant = nouvelles_transitions[
                (courant, symbole)
            ]

            parcours.append({
                "position": position,
                "symbole": symbole,
                "depart": courant,
                "arrivee": suivant
            })

            courant = suivant

        accepte = courant in nouveaux_finaux

        if not accepte:

            raise RuntimeError(
                "Incohérence : la minimisation "
                "a modifié le langage reconnu."
            )

        # =====================================================
        # 10. DOSSIER DES IMAGES
        # =====================================================

        # Chaque reconnaissance possède son propre dossier

        dossier = (
            Path("outputs")
            / "animation_afd"
            / uuid4().hex
        )

        dossier.mkdir(
            parents=True,
            exist_ok=True
        )

        images = []

        etats_visites = set()

        # =====================================================
        # 11. GÉNÉRATION DES ÉTAPES COLORÉES
        # =====================================================

        nombre_etapes = len(parcours) + 2

        for numero in range(nombre_etapes):

            # ---------------------------------------------
            # ÉTAT ACTIF
            # ---------------------------------------------

            if numero == 0:

                actif = nouvel_initial

                transition_active = None

            elif numero <= len(parcours):

                etape = parcours[
                    numero - 1
                ]

                etats_visites.add(
                    etape["depart"]
                )

                actif = etape["arrivee"]

                transition_active = (
                    etape["depart"],
                    etape["symbole"],
                    etape["arrivee"]
                )

            else:

                actif = courant

                transition_active = None

            # ---------------------------------------------
            # CRÉATION DU GRAPHE
            # ---------------------------------------------

            graphe = Digraph(
                format="png",
                engine="dot"
            )

            graphe.attr(
                rankdir="LR",
                nodesep="0.45",
                ranksep="0.65",
                dpi="180",
                bgcolor="transparent"
            )

            graphe.attr(
                "node",
                fontname="Arial",
                fontsize="13"
            )

            graphe.attr(
                "edge",
                fontname="Arial",
                fontsize="12",
                arrowsize="0.8"
            )

            graphe.attr(
                label=(
                    f"AFD minimal — "
                    f"étape {numero}/{nombre_etapes - 1}"
                ),
                labelloc="t",
                fontsize="16"
            )

            # ---------------------------------------------
            # FLÈCHE INITIALE
            # ---------------------------------------------

            graphe.node(
                "__debut_animation__",
                label="",
                shape="point"
            )

            graphe.edge(
                "__debut_animation__",
                nouvel_initial
            )

            # ---------------------------------------------
            # COLORATION DES ÉTATS
            # ---------------------------------------------

            for etat in sorted(
                nouveaux_etats,
                key=lambda x: int(x[1:])
            ):

                # Couleur normale
                couleur = "white"

                # État déjà visité
                if etat in etats_visites:

                    couleur = "#FFE082"

                # État actuellement actif
                if etat == actif:

                    couleur = "#90CAF9"

                # Dernière étape : état final accepté
                if (
                    numero == nombre_etapes - 1
                    and etat == actif
                ):

                    couleur = "#81C784"

                forme = (
                    "doublecircle"
                    if etat in nouveaux_finaux
                    else "circle"
                )

                graphe.node(
                    etat,
                    label=etat,
                    shape=forme,
                    style="filled",
                    fillcolor=couleur,
                    fontcolor="black",
                    color="#546E7A",
                    width="0.85",
                    height="0.85"
                )

            # ---------------------------------------------
            # COLORATION DES TRANSITIONS
            # ---------------------------------------------

            for (depart, symbole), arrivee in sorted(
                nouvelles_transitions.items()
            ):

                transition = (
                    depart,
                    symbole,
                    arrivee
                )

                est_active = (
                    transition == transition_active
                )

                couleur = (
                    "#1976D2"
                    if est_active
                    else "#607D8B"
                )

                graphe.edge(
                    depart,
                    arrivee,
                    label=str(symbole),
                    color=couleur,
                    fontcolor=couleur,
                    penwidth=(
                        "3"
                        if est_active
                        else "1.3"
                    )
                )

            # ---------------------------------------------
            # ENREGISTREMENT DE L'IMAGE
            # ---------------------------------------------

            chemin = graphe.render(
                filename=str(
                    dossier / f"etape_{numero}"
                ),
                cleanup=True,
                view=False
            )

            images.append(
                str(Path(chemin).resolve())
            )

        # =====================================================
        # 12. RETOUR DU RÉSULTAT
        # =====================================================

        return {
            "statut": "ACCEPTE",
            "accepte": True,
            "message": "Mot reconnu",
            "afd_minimal": afd_minimal,
            "parcours": parcours,
            "images": images
        }

    # =========================================================
    # ARRÊTER LA COLORATION
    # =========================================================

    def arreter_coloration(self):

        self.timer_coloration.stop()

        self.images_colorees = []

        self.indice_coloration = 0

    # =========================================================
    # LANCER LA COLORATION
    # =========================================================

    def lancer_coloration(self):

        self.timer_coloration.stop()

        if not self.images_colorees:

            self.show_error(
                "Aucune image disponible pour la coloration."
            )

            return

        self.indice_coloration = 0

        # Afficher l'onglet Visualisation
        self.result_tabs.setCurrentWidget(
            self.graph_tab
        )

        # L'image affichée est celle de l'AFD minimal
        self.current_automaton_type = "AFD"

        # Première étape immédiatement
        self.afficher_etape_suivante()

        # Démarrer les étapes suivantes
        if self.indice_coloration < len(
            self.images_colorees
        ):

            self.timer_coloration.start()

    # =========================================================
    # AFFICHER L'ÉTAPE SUIVANTE
    # =========================================================

    def afficher_etape_suivante(self):

        if self.indice_coloration >= len(
            self.images_colorees
        ):

            self.timer_coloration.stop()
            return

        chemin = self.images_colorees[
            self.indice_coloration
        ]

        # Utiliser la fonction d'affichage existante
        self.display_graph_image(
            chemin,
            conserver_zoom=True
        )

        self.indice_coloration += 1

        if self.indice_coloration >= len(
            self.images_colorees
        ):

            self.timer_coloration.stop()

    # =========================================================
    # GÉNÉRATION GRAPHVIZ AFN
    # =========================================================

    def generer_graph_afn(
        self,
        afn,
        nom_fichier,
        regex=None,
        trace=None
    ):

        graphe = Digraph(
            format="png",
            engine="dot"
        )

        graphe.attr(
            rankdir="LR",
            nodesep="0.45",
            ranksep="0.65",
            dpi="180",
            bgcolor="transparent"
        )

        graphe.attr(
            "node",
            fontname="Arial",
            fontsize="13"
        )

        graphe.attr(
            "edge",
            fontname="Arial",
            fontsize="12",
            arrowsize="0.8"
        )

        if regex:

            graphe.attr(
                label=f"AFN — {regex}",
                labelloc="t",
                fontsize="16"
            )

        visites = {}

        compteur = 0

        def obtenir_nom(etat):

            nonlocal compteur

            if etat not in visites:

                visites[etat] = (
                    f"Q{compteur}"
                )

                compteur += 1

            return visites[etat]

        graphe.node(
            "debut",
            label="",
            shape="point"
        )

        nom_initial = obtenir_nom(
            afn.start
        )

        graphe.edge(
            "debut",
            nom_initial
        )

        file = deque(
            [afn.start]
        )

        etats_traites = set()

        while file:

            etat = file.popleft()

            if etat in etats_traites:
                continue

            etats_traites.add(
                etat
            )

            nom_etat = obtenir_nom(
                etat
            )

            graphe.node(
                nom_etat,
                label=nom_etat,
                shape=(
                    "doublecircle"
                    if etat.is_accept
                    else "circle"
                ),
                width="0.75",
                height="0.75"
            )

            for symbole, destinations in (
                etat.transitions.items()
            ):

                etiquette = (
                    "ε"
                    if symbole == ""
                    else str(symbole)
                )

                for destination in destinations:

                    nom_destination = (
                        obtenir_nom(destination)
                    )

                    graphe.edge(
                        nom_etat,
                        nom_destination,
                        label=etiquette
                    )

                    if destination not in etats_traites:

                        file.append(
                            destination
                        )

        dossier = Path("outputs")

        dossier.mkdir(
            parents=True,
            exist_ok=True
        )

        resultat = graphe.render(
            filename=str(
                dossier / nom_fichier
            ),
            cleanup=True,
            view=False
        )

        return str(
            Path(resultat).resolve()
        )

    # =========================================================
    # GÉNÉRATION GRAPHVIZ AFD
    # =========================================================

    def generer_graph_afd(
        self,
        afd,
        nom_fichier,
        regex=None,
        trace=None
    ):

        graphe = Digraph(
            format="png",
            engine="dot"
        )

        graphe.attr(
            rankdir="LR",
            nodesep="0.45",
            ranksep="0.65",
            dpi="180",
            bgcolor="transparent"
        )

        graphe.attr(
            "node",
            fontname="Arial",
            fontsize="13"
        )

        graphe.attr(
            "edge",
            fontname="Arial",
            fontsize="12",
            arrowsize="0.8"
        )

        if regex:

            graphe.attr(
                label=f"AFD — {regex}",
                labelloc="t",
                fontsize="16"
            )

        initial = afd["initial"]

        finaux = set(
            afd["finaux"]
        )

        transitions = afd["transitions"]

        # Récupération des états
        etats = {initial}

        etats.update(finaux)

        for (depart, symbole), arrivee in (
            transitions.items()
        ):

            etats.add(depart)
            etats.add(arrivee)

        # Attribution de noms lisibles
        noms = {
            initial: "Q0"
        }

        for etat in etats:

            if etat not in noms:

                noms[etat] = (
                    f"Q{len(noms)}"
                )

        # État initial
        graphe.node(
            "debut",
            label="",
            shape="point"
        )

        graphe.edge(
            "debut",
            noms[initial]
        )

        # États
        for etat in etats:

            graphe.node(
                noms[etat],
                label=noms[etat],
                shape=(
                    "doublecircle"
                    if etat in finaux
                    else "circle"
                ),
                width="0.85",
                height="0.85"
            )

        # Transitions
        for (depart, symbole), arrivee in (
            transitions.items()
        ):

            graphe.edge(
                noms[depart],
                noms[arrivee],
                label=str(symbole)
            )

        dossier = Path("outputs")

        dossier.mkdir(
            parents=True,
            exist_ok=True
        )

        resultat = graphe.render(
            filename=str(
                dossier / nom_fichier
            ),
            cleanup=True,
            view=False
        )

        return str(
            Path(resultat).resolve()
        )

    # =========================================================
    # AFFICHAGE D'UN AUTOMATE
    # =========================================================

    def display_automaton_graph(
        self,
        automaton_type,
        automaton_obj,
        regex=None,
        nom_fichier=None,
        trace=None
    ):

        if automaton_obj is None:

            self.display_graph_message(
                "Automate inexistant."
            )

            return

        automaton_type = (
            automaton_type.upper()
        )

        effective_regex = (
            regex
            if regex is not None
            else self.current_regex
        )

        if nom_fichier is None:

            nom_fichier = (
                f"automate_{automaton_type.lower()}"
            )

        try:

            if automaton_type == "AFN":

                image_path = self.generer_graph_afn(
                    automaton_obj,
                    nom_fichier,
                    effective_regex,
                    trace
                )

            elif automaton_type == "AFD":

                image_path = self.generer_graph_afd(
                    automaton_obj,
                    nom_fichier,
                    effective_regex,
                    trace
                )

            else:

                self.show_error(
                    f"Automate inconnu : {automaton_type}"
                )

                return

            self.current_automaton_type = (
                automaton_type
            )

            self.display_graph_image(
                image_path
            )

        except Exception as erreur:

            self.show_error(
                f"Erreur de visualisation : {erreur}"
            )

    # =========================================================
    # AFFICHAGE DIRECT AFN
    # =========================================================

    def display_afn(
        self,
        afn,
        regex=None,
        nom_fichier="automate_afn"
    ):

        self.current_afn = afn

        self.display_automaton_graph(
            "AFN",
            afn,
            regex,
            nom_fichier
        )

    # =========================================================
    # AFFICHAGE DES IMAGES
    # =========================================================

    def display_graph_image(
        self,
        image_path,
        conserver_zoom=False
    ):

        pixmap = QPixmap(
            str(image_path)
        )

        if pixmap.isNull():

            self.show_error(
                f"Impossible de charger l'image : {image_path}"
            )

            return

        self.current_graph_pixmap = pixmap

        if not conserver_zoom:

            self.zoom_factor = 1.0

        self.update_graph_display()

    # =========================================================
    # ACTUALISATION DU GRAPHE
    # =========================================================

    def update_graph_display(self):

        if self.current_graph_pixmap is None:
            return

        largeur = max(
            1,
            int(
                self.current_graph_pixmap.width()
                * self.zoom_factor
            )
        )

        hauteur = max(
            1,
            int(
                self.current_graph_pixmap.height()
                * self.zoom_factor
            )
        )

        pixmap = self.current_graph_pixmap.scaled(
            largeur,
            hauteur,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        self.graph_message.setPixmap(
            pixmap
        )

        self.graph_message.setText("")

        self.graph_message.resize(
            pixmap.size()
        )

        self.zoom_label.setText(
            f"{int(self.zoom_factor * 100)} %"
        )

    # =========================================================
    # ZOOM AVANT
    # =========================================================

    def zoom_in(self):

        if self.current_graph_pixmap is None:
            return

        self.zoom_factor = min(
            self.zoom_factor + 0.15,
            4.0
        )

        self.update_graph_display()

    # =========================================================
    # ZOOM ARRIÈRE
    # =========================================================

    def zoom_out(self):

        if self.current_graph_pixmap is None:
            return

        self.zoom_factor = max(
            self.zoom_factor - 0.15,
            0.25
        )

        self.update_graph_display()

    # =========================================================
    # AJUSTER À LA FENÊTRE
    # =========================================================

    def fit_graph(self):

        if self.current_graph_pixmap is None:
            return

        largeur = max(
            1,
            self.graph_scroll.viewport().width() - 30
        )

        hauteur = max(
            1,
            self.graph_scroll.viewport().height() - 30
        )

        facteur_x = (
            largeur
            / self.current_graph_pixmap.width()
        )

        facteur_y = (
            hauteur
            / self.current_graph_pixmap.height()
        )

        self.zoom_factor = max(
            0.1,
            min(
                facteur_x,
                facteur_y,
                4.0
            )
        )

        self.update_graph_display()

    # =========================================================
    # AFFICHAGE DES ERREURS
    # =========================================================

    def show_error(self, message):

        self.error_label.setText(
            "Erreur : " + str(message)
        )

    # =========================================================
    # NETTOYAGE DES RÉSULTATS
    # =========================================================

    def clear_results(self):

        # Arrêter la coloration
        self.arreter_coloration()

        self.mot_en_attente = None

        self.error_label.clear()

        self.analysis_output.clear()
        self.transitions_output.clear()
        self.trace_output.clear()

        self.current_trace = []

        self.current_graph_pixmap = None

        self.current_afn = None
        self.current_afd = None

        self.recognition_result.setText(
            "En attente de la construction..."
        )

        self.display_graph_message(
            "Construction en cours..."
        )

        self.automaton_selector.setEnabled(False)

        self.word_input.setEnabled(False)

        self.test_button.setEnabled(False)