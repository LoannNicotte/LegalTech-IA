import google.generativeai as genai
import json
import os
import typing_extensions as typing

# --- CONFIGURATION ---
GOOGLE_API_KEY = "AIzaSyC0xKBtLdj17M6HjFY1P4t3nl7nikYIk94" # ⚠️ Collez votre clé ici
FICHIER_SOURCE = "tous_les_arrets.jsonl"    # Le fichier téléchargé par le script 1

# --- DÉFINITION DE LA STRUCTURE ATTENDUE (SCHEMA) ---
class FacteursCles(typing.TypedDict):
    anciennete_annees: float
    age_victime: int
    faute_caracterisee: str
    contexte: str

class Prejudice(typing.TypedDict):
    type_prejudice: str  # ex: "Licenciement sans cause réelle et sérieuse"
    montant_demande: float
    montant_accorde: float
    monnaie: str
    facteurs: FacteursCles
    raisonnement_juge: str

class AnalyseArret(typing.TypedDict):
    id_decision: str
    domaine: str
    prejudices: list[Prejudice]

# --- INITIALISATION ---
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash-l",
    generation_config={
        "response_mime_type": "application/json",
        "response_schema": AnalyseArret,
        "temperature": 0.1 # Zéro créativité, on veut des faits
    }
)

# --- LE PROMPT (Le cœur de votre IA) ---
SYSTEM_PROMPT = """
Tu es un expert juridique et Data Scientist spécialisé dans l'analyse de la jurisprudence civile et sociale française.
Ta mission est de structurer des données brutes pour entraîner un algorithme de justice prédictive (calcul de quantum).

Voici tes instructions strictes :

1. OBJECTIF
Pour chaque décision fournie, tu must extraire chaque "chef de préjudice" distinct (ex: Licenciement sans cause réelle et sérieuse, Harcèlement moral, Préjudice corporel, Concurrence déloyale, etc.).

2. RÈGLES D'EXTRACTION
- IGNORE les frais de procédure (Article 700, dépens) et l'exécution provisoire.
- IGNORE les sommes liées aux rappels de salaire purs (heures supp, congés payés) SAUF s'ils sont contestés à titre de dommages-intérêts.
- CONCENTRE-TOI sur les indemnités compensatoires (Dommages-intérêts).
- SI AUCUNE CONDAMNATION n'est prononcée (Rejet, Irrecevabilité), renvoie une liste vide pour ce dossier.

3. STRUCTURE DE SORTIE (JSON)
Pour chaque décision, renvoie un objet JSON respectant scrupuleusement ce schéma :

{
  "id_decision": "ID fourni en entrée",
  "domaine": "Droit du travail" ou "Droit de la famille" ou "Responsabilité civile",
  "prejudices": [
    {
      "intitule": "Nom juridique précis du préjudice (ex: Indemnité pour licenciement nul)",
      "montant_demande": (float ou null) Le montant réclamé par le demandeur si mentionné,
      "montant_accorde": (float) Le montant final accordé par le juge (0 si rejeté),
      "monnaie": "EUR",
      "facteurs_cles": {
        // Extrais ici les variables qui ont influencé le calcul (ex: Ancienneté, Age, CA entreprise)
        "anciennete_annees": (float ou null),
        "age_salarie": (int ou null),
        "taille_entreprise": (str ou null),
        "type_faute": (str ou null, ex: "Faute grave")
      },
      "raisonnement_juge": "Une phrase synthétique expliquant pourquoi ce montant précis a été choisi (ex: 'Montant réduit car le salarié a retrouvé un emploi rapidement')."
    }
  ]
}

4. FORMATTAGE
- Ne réponds JAMAIS par du texte ou du Markdown. Uniquement une liste d'objets JSON.
- Transforme les montants écrits en toutes lettres en nombres (ex: "quinze mille euros" -> 15000.0).
"""

def get_one_decision():
    """Récupère une décision réelle ou utilise un exemple factice"""
    if os.path.exists(FICHIER_SOURCE):
        print(f"📂 Lecture de la première ligne de {FICHIER_SOURCE}...")
        with open(FICHIER_SOURCE, "r", encoding="utf-8") as f:
            line = f.readline()
            if line:
                return json.loads(line)

def main():
    # 1. Récupérer la donnée
    decision = get_one_decision()
    id_doc = decision.get("id", "Inconnu")
    texte = decision.get("text", "")[:30000] # On tronque pour le test

    print(f"🧠 Envoi de la décision {id_doc} à Gemini...")
    print("-" * 30)

    # 2. Appel API
    try:
        response = model.generate_content([SYSTEM_PROMPT, f"TEXTE DE LA DÉCISION :\n{texte}"])
        resultat = json.loads(response.text)
        
        # 3. Affichage Console (Joli)
        print(json.dumps(resultat, indent=4, ensure_ascii=False))
        
        # 4. Sauvegarde fichier
        filename = "test_prompt_resultat.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(resultat, f, indent=4, ensure_ascii=False)
        
        print("-" * 30)
        print(f"✅ Succès ! Le résultat est enregistré dans '{filename}'")
        print("👉 Ouvrez ce fichier pour vérifier si l'IA a bien compris les consignes.")

    except Exception as e:
        print(f"❌ Erreur : {e}")

if __name__ == "__main__":
    main()