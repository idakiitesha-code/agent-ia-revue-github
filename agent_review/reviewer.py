import tempfile
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone

from .github_client import GitHubClient
from .analyzers import analyze_python_files
from .ai_reviewer import summarize_with_ai
from .reporting import save_report, build_github_comment


MAX_FILE_BYTES = 500_000
MAX_FILES = 80


def _safe_relative_path(path):
    p = PurePosixPath(path)
    if p.is_absolute() or ".." in p.parts:
        return None
    if not path.endswith(".py"):
        return None
    return p


class PullRequestReviewer:
    def __init__(self):
        self.github = GitHubClient()

    def review(self, number, publish=False):
        pr = self.github.get_pull_request(number)
        files = self.github.get_pull_request_files(number)
        head_sha = pr["head"]["sha"]
        downloaded, skipped = [], []

        with tempfile.TemporaryDirectory(prefix="pr_review_") as temp_dir:
            root = Path(temp_dir)
            for item in files[:MAX_FILES]:
                relative = _safe_relative_path(item.get("filename", ""))
                if relative is None:
                    skipped.append({"file": item.get("filename"), "reason": "Fichier non Python ou chemin refusé."})
                    continue
                try:
                    content = self.github.get_file_content(str(relative), head_sha)
                    if len(content) > MAX_FILE_BYTES:
                        skipped.append({"file": str(relative), "reason": "Fichier trop volumineux."})
                        continue
                    destination = root.joinpath(*relative.parts)
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(content)
                    downloaded.append({"file": str(relative), "status": "collecté"})
                except Exception as exc:
                    skipped.append({"file": str(relative), "reason": str(exc)[:300]})

            analyses = analyze_python_files(root)
            metadata = {
                "number": pr["number"], "title": pr.get("title"),
                "body": pr.get("body"), "state": pr.get("state"),
                "url": pr.get("html_url"), "head_sha": head_sha,
                "base_branch": pr["base"]["ref"], "head_branch": pr["head"]["ref"],
            }
            # Le patch apporte à l'IA le contexte des changements, sans lui transmettre
            # l'intégralité du dépôt. Les extraits sont tronqués pour limiter le volume.
            patch_by_name = {
                item.get("filename"): (item.get("patch") or "")[:5000]
                for item in files
            }
            file_summaries = [
                {
                    "file": x["file"],
                    "status": x["status"],
                    "patch": patch_by_name.get(x["file"], "Patch indisponible.")[:5000],
                }
                for x in downloaded
            ]
            ai_review = summarize_with_ai(metadata, file_summaries, analyses)

        report = {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "pull_request": metadata,
            "files_collected": downloaded,
            "files_skipped": skipped,
            "analyses": analyses,
            "ai_review": ai_review,
            "safety": {
                "tests_executed": False,
                "untrusted_code_executed": False,
                "automatic_merge": False,
                "publication_requested": bool(publish),
            },
        }
        output = save_report(report, f"reports/pr_{number}.json")
        report["report_path"] = output

        if publish:
            self.github.publish_comment(number, build_github_comment(report))
            report["github_comment_published"] = True
        else:
            report["github_comment_published"] = False
        return report
