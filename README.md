# Agent IA de revue automatique des Pull Requests GitHub

MVP Python : collecte d'une PR, analyses statiques de sécurité et de qualité,
synthèse assistée par IA et rapport JSON.

## 1. Installation

Python 3.10 ou supérieur est recommandé.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS / Linux
```

Renseigner `GITHUB_TOKEN` et `GITHUB_REPOSITORY` dans `.env`.
La clé `OPENAI_API_KEY` est facultative.

## 2. Lancer une revue

```bash
python main.py --pr 12
```

Le rapport est créé dans `reports/pr_12.json`.
Par défaut, aucune publication n'est faite sur GitHub.

Pour publier un commentaire récapitulatif après vérification humaine :

```bash
python main.py --pr 12 --publish
```

Le token doit alors disposer du droit d'écriture nécessaire sur les Pull Requests.
N'utiliser cette option qu'après avoir vérifié le rapport.

## 3. Lancer le serveur MCP (facultatif)

```bash
python mcp_server.py
```

Le serveur expose un outil `analyser_pull_request` pour déclencher une revue.
Configurer le client MCP avec le répertoire du projet et les variables d'environnement.

## 4. Fonctionnement

1. GitHub fournit les métadonnées et la liste des fichiers de la PR.
2. L'agent télécharge uniquement les fichiers Python concernés dans un répertoire temporaire.
3. Bandit et Ruff effectuent des analyses statiques. Les tests du dépôt ne sont pas exécutés.
4. L'IA résume les constats vérifiés et formule des recommandations prudentes.
5. Le rapport JSON conserve les sorties des outils et les limites de l'analyse.
6. La publication sur GitHub est facultative et nécessite l'option explicite `--publish`.

## 5. Sécurité et limites

- Ne jamais placer un token dans le code, le notebook ou le dépôt.
- Commencer avec un token GitHub en lecture seule.
- Ne pas exécuter le code de la PR ni ses tests sur la machine de travail.
- Les scanners analysent les fichiers localement ; ils ne garantissent pas l'absence de vulnérabilité.
- Les fichiers binaires, trop volumineux ou non Python sont ignorés par ce MVP.
- L'analyse IA est une aide : toute conclusion doit être vérifiée par un développeur.

## 6. Structure

- `agent_review/github_client.py` : communication avec l'API GitHub.
- `agent_review/analyzers.py` : lancement de Bandit et Ruff.
- `agent_review/ai_reviewer.py` : synthèse facultative par IA.
- `agent_review/reviewer.py` : orchestration et rapport.
- `agent_review/reporting.py` : sauvegarde JSON et commentaire.
- `main.py` : interface en ligne de commande.
- `mcp_server.py` : exposition facultative via MCP.
