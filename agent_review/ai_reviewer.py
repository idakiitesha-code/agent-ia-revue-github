import json
import os


def summarize_with_ai(pr_metadata, file_summaries, tool_results):
    """Retourne une synthèse IA si OPENAI_API_KEY est configurée."""
    if not os.getenv("OPENAI_API_KEY"):
        return {
            "enabled": False,
            "summary": "Analyse IA désactivée : renseigner OPENAI_API_KEY pour l'activer.",
            "severity": "à déterminer",
            "recommendations": [],
            "limitations": ["La synthèse repose uniquement sur les sorties des outils."],
        }

    from openai import OpenAI
    client = OpenAI()
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    payload = {
        "pull_request": {
            "title": pr_metadata.get("title"),
            "number": pr_metadata.get("number"),
            "body": (pr_metadata.get("body") or "")[:3000],
        },
        "files": file_summaries,
        "analyses": tool_results,
    }

    instructions = """
Tu es un assistant de revue de code Python.
Utilise exclusivement les preuves fournies dans les résultats des outils.
N'invente jamais de vulnérabilité, de ligne ou de preuve.
Distingue les constats confirmés des hypothèses et des contrôles non exécutés.
Ne révèle aucun secret éventuellement présent dans les extraits.
Réponds en français et produis un objet JSON avec les clés :
summary (texte), severity (faible|moyenne|élevée|critique|à déterminer),
findings (liste d'objets avec title, severity, evidence, recommendation),
recommendations (liste), limitations (liste).
Si les données sont insuffisantes, dis-le explicitement.
"""
    response = client.responses.create(
        model=model,
        instructions=instructions,
        input=json.dumps(payload, ensure_ascii=False),
    )
    raw = response.output_text.strip()
    try:
        return {"enabled": True, "model": model, "result": json.loads(raw)}
    except json.JSONDecodeError:
        return {
            "enabled": True, "model": model,
            "result": {"summary": raw, "severity": "à déterminer",
                       "findings": [], "recommendations": [],
                       "limitations": ["La réponse IA n'a pas respecté le format JSON."]},
        }
