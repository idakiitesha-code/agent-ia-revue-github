import os
import requests


class GitHubClient:
    """Client minimal GitHub REST API."""

    def __init__(self):
        self.token = os.getenv("GITHUB_TOKEN")
        self.repository = os.getenv("GITHUB_REPOSITORY")
        if not self.token or not self.repository or "/" not in self.repository:
            raise ValueError("Définir GITHUB_TOKEN et GITHUB_REPOSITORY=proprietaire/depot.")
        self.base = f"https://api.github.com/repos/{self.repository}"
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        })

    def _get(self, url, params=None):
        response = self.session.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()

    def get_pull_request(self, number):
        return self._get(f"{self.base}/pulls/{number}")

    def get_pull_request_files(self, number):
        files, page = [], 1
        while True:
            batch = self._get(
                f"{self.base}/pulls/{number}/files",
                params={"per_page": 100, "page": page},
            )
            files.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        return files

    def get_file_content(self, path, ref):
        # Le chemin est transmis comme segment d'URL encodé par requests.
        from urllib.parse import quote
        url = f"{self.base}/contents/{quote(path, safe='/')}"
        response = self.session.get(url, params={"ref": ref}, timeout=30)
        response.raise_for_status()
        data = response.json()
        if data.get("encoding") != "base64":
            raise ValueError(f"Encodage non pris en charge pour {path}")
        import base64
        return base64.b64decode(data["content"])

    def publish_comment(self, number, body):
        response = self.session.post(
            f"{self.base}/issues/{number}/comments",
            json={"body": body},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def close_issue(self, issue_number):
        """Ferme une issue GitHub."""
        response = self.session.patch(
            f"{self.base}/issues/{issue_number}",
            json={"state": "closed"},
            timeout=30,
        )
        response.raise_for_status()
        return response.json()

    def publish_review_comment(self, number, commit_sha, path, line, body):
        """Poste un commentaire sur une ligne précise du diff de la PR."""
        response = self.session.post(
            f"{self.base}/pulls/{number}/reviews",
            json={
                "commit_id": commit_sha,
                "event": "COMMENT",
                "comments": [
                    {
                        "path": path,
                        "line": line,
                        "body": body,
                    }
                ],
            },
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
