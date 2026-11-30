import sys

from PySide6.QtWidgets import QApplication

from interface.main_window import MainWindow

from interface.services.automata_service import (
    automata_service,
)

from interface.services.backend_adapter import (
    connecter_algorithmes,
)


def main():

    app = QApplication(sys.argv)

    app.setApplicationName("AutomataCore")
    app.setOrganizationName("AutomataCore")

    # Enregistrement des fonctions du moteur.
    connecter_algorithmes(automata_service)

    # Création de la fenêtre.
    window = MainWindow()

    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()