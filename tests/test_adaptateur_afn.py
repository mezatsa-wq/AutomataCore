from coeur.AFN import compiler_regex
from coeur.adaptateur_afn import convertir_afn_en_dictionnaire
from coeur.afn_afd import afn_vers_afd
from coeur.reconnaissance import reconnaitre_mot


def test_conversion_afn_vers_afd():
    alphabet = {"a", "b", "c"}
    regex = "(a|b)*c"

    # Construction de l'AFN avec le code de Thompson existant
    afn = compiler_regex(regex, alphabet)

    assert afn is not None

    # Conversion de l'objet NFA en dictionnaire
    afn_normalise = convertir_afn_en_dictionnaire(afn, alphabet)

    assert "initial" in afn_normalise
    assert "finaux" in afn_normalise
    assert "transitions" in afn_normalise
    assert "alphabet" in afn_normalise

    # Déterminisation
    afd = afn_vers_afd(afn_normalise)

    assert afd is not None
    assert afd["initial"] is not None
    assert afd["finaux"]

    # Reconnaissance de quelques mots
    resultat1 = reconnaitre_mot(afd, "c")
    resultat2 = reconnaitre_mot(afd, "abc")
    resultat3 = reconnaitre_mot(afd, "ab")
    resultat4 = reconnaitre_mot(afd, "baac")

    assert resultat1["accepte"] is True
    assert resultat2["accepte"] is True
    assert resultat3["accepte"] is False
    assert resultat4["accepte"] is True

    print("Test complet AFN -> AFD -> reconnaissance réussi !")