from github import Github
import os

def get_github_client():
    token = os.environ["GITHUB_TOKEN"]
    return Github(token)


def get_pr_files(repo_name: str, pr_number : int):
    """ Returns list of changed files with thier diffr"""
    gh = get_github_client()
    repo = gh.get_repo(repo_name)
    pr = repo.get_pull(pr_number)

    files_data = []

    for file in pr.get_files():
        if file.filename.endswith(".py"):
            files_data.append({
                "filename": file.filename,
                "patch": file.patch,
                "status": file.status,
                "additions": file.additions,
                "deletions": file.deletions,
            })

    return files_data


def post_review_comment(repo_name: str, pr_number: int, body: str, commit_sha: str = None):
    """Posts a general review commoent on PR"""
    gh = get_github_client()
    repo = gh.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    pr.create_issue_comment(body)
