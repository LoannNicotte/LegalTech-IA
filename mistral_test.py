import ollama
import json
import os

# Remplacer par "mistral-nemo" si vous l'avez téléchargé (recommandé !)
MODEL = "mistral-nemo" 
FICHIER_SOURCE = "projet/Droit/tous_les_arrets.jsonl"


# --- LE NOUVEAU PROMPT (Technique One-Shot) ---
system_prompt = """
Tu es un assistant d'extraction de données juridiques.
Ta tâche est de convertir une décision de justice en un objet JSON strict.

RÈGLES IMPORTANTES :
1. Extrais uniquement les condamnations financières (Dommages-intérêts).
2. Ignore l'article 700 et les dépens.
3. Si une demande est rejetée, mets "montant_accorde": 0.
4. Ne parle pas, renvoie JUSTE le JSON.

--- EXEMPLE D'ATTENDU ---
Texte : "La cour juge le licenciement abusif. Le salarié avait 5 ans d'ancienneté. Elle condamne l'employeur à verser 10 000 euros. Elle rejette la demande de 5000 euros pour préjudice moral."

Réponse JSON :
{
  "domaine": "Droit du travail",
  "prejudices": [
    {
      "intitule": "Licenciement abusif",
      "montant_demande": null,
      "montant_accorde": 10000.0,
      "facteurs": { "anciennete": "5 ans", "age": null, "contexte": "Licenciement sans cause" }
    },
    {
      "intitule": "Préjudice moral",
      "montant_demande": 5000.0,
      "montant_accorde": 0.0,
      "facteurs": {}
    }
  ]
}
-------------------------
"""

print(f"🧠 Analyse avec {MODEL} en cours...")

def get_one_decision():
    """Récupère une décision réelle ou utilise un exemple factice"""
    if os.path.exists(FICHIER_SOURCE):
        print(f"📂 Lecture de la première ligne de {FICHIER_SOURCE}...")
        with open(FICHIER_SOURCE, "r", encoding="utf-8") as f:
            line = f.readline()
            if line:
                return json.loads(line)

try:
    arret_test = get_one_decision().get("text")
    response = ollama.chat(
        model=MODEL,
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': f"Analyse cet arrêt :\n{arret_test}"}
        ],
        format='json', # Force le mode JSON d'Ollama
        options={'temperature': 0.0} # Zéro créativité pour éviter les erreurs
    )

    content = response['message']['content']
    
    # Vérification et affichage
    data = json.loads(content)
    print(json.dumps(data, indent=2, ensure_ascii=False))

except Exception as e:
    print(f"❌ Erreur : {e}")