"""Serveur MCP facultatif : expose l'analyse d'une Pull Request."""
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

from agent_review.reviewer import PullRequestReviewer

load_dotenv()
mcp = FastMCP("agent-revue-github")


@mcp.tool()
def analyser_pull_request(numero_pr: int) -> dict:
    """Analyse une PR GitHub et retourne le rapport JSON. Ne publie aucun commentaire."""
    return PullRequestReviewer().review(numero_pr, publish=False)


if __name__ == "__main__":
    mcp.run()
