from coeur.AFN import compiler_regex
from coeur.adaptateur_afn import convertir_afn_en_dictionnaire
from coeur.afn_afd import afn_vers_afd
from coeur.reconnaissance import reconnaitre_mot


def construire_afd(regex, alphabet):
    afn = compiler_regex(regex, alphabet)
    afn_dict = convertir_afn_en_dictionnaire(afn, alphabet)
    return afn_vers_afd(afn_dict)


def test_reconnaissance_symboles_simples():
    alphabet = {"a", "b"}
    afd = construire_afd("a*b", alphabet)

    assert reconnaitre_mot(afd, "b")["accepte"]
    assert reconnaitre_mot(afd, "aaab")["accepte"]
    assert not reconnaitre_mot(afd, "aaa")["accepte"]


# def test_reconnaissance_symbole_compose():
#     alphabet = {"ab", "bonjour"}
#     afd = construire_afd("abbonjour", alphabet)
#
#     assert reconnaitre_mot(
#         afd, ["ab", "bonjour"]
#     )["accepte"]
#

def test_reconnaissance_mot_vide():
    alphabet = {"a", "b"}
    afd = construire_afd("a*", alphabet)

    assert reconnaitre_mot(afd, "")["accepte"]


def test_decoupage_ambigu():
    alphabet = {"a", "b", "ab"}
    afd = construire_afd("a*b*", alphabet)

    resultat = reconnaitre_mot(afd, "ab")

    assert resultat["statut"] == "AMBIGU"


def test_symbole_interdit():
    alphabet = {"a", "b"}
    afd = construire_afd("a*b", alphabet)

    resultat = reconnaitre_mot(afd, "ac")

    assert resultat["statut"] == "ERREUR_ALPHABET"