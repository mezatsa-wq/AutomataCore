from interface.services.backend_adapter import (
    lire_alphabet,
    analyser_expression,
    construire_afn,
)

print("===== TEST 1 : ALPHABET =====")

alphabet = "a,b"
expression = "a|b"

print("Alphabet lu :", lire_alphabet(alphabet))

print("\n===== TEST 2 : ANALYSE COMPLETE =====")

resultat = analyser_expression(alphabet, expression)

print("Valid :", resultat.valid)
print("Tokens :", resultat.tokens)
print("AST :", resultat.ast)
print("Message :", resultat.message)

print("\n===== TEST 3 : CONSTRUCTION AFN =====")

if resultat.valid:

    try:
        afn = construire_afn(alphabet, expression)

        print("AFN construit :", afn.automaton)
        print("Image :", afn.image_path)
        print("Message :", afn.message)

    except Exception as erreur:

        print("ERREUR AFN :", repr(erreur))

else:

    print("Construction impossible à cause de l'analyse.")

print("\n===== FIN =====")