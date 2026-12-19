import argparse

from dotenv import load_dotenv

from agent_review.reviewer import PullRequestReviewer


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Agent IA de revue de Pull Requests GitHub")
    parser.add_argument("--pr", type=int, required=True, help="Numéro de la Pull Request")
    parser.add_argument("--publish", action="store_true",
                        help="Publier le commentaire récapitulatif sur GitHub")
    args = parser.parse_args()

    report = PullRequestReviewer().review(args.pr, publish=args.publish)
    print(f"Revue terminée. Rapport : {report['report_path']}")
    print(f"Commentaire GitHub publié : {report['github_comment_published']}")


if __name__ == "__main__":
    main()
