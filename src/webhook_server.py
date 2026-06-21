from fastapi import FastAPI, Request
import hmac, hashlib, os
from src.github_client import get_pr_files, post_review_comment
from src.ast_analyzer import extract_functions, detect_missing_docstrings, detect_long_functions
from src.reviewer import review_function_change

app = FastAPI(title="AI Code Review Assistant")

WEBHOOK_SECRET = os.environ.get("GITHUB_WEBHOOK_SECRET","")

def verify_signature(payload_body: bytes, signature_header: str) -> bool:
    if not WEBHOOK_SECRET:
        return True
    expected = "sha256" + hmac.new(
        WEBHOOK_SECRET.encode(), payload_body, hashlib.sha256
    ).hexdigest

    return hmac.compare_digest(expected, signature_header)

@app.post("/webhook")
async def github_webhook(request: Request):
    payload = await request.json()
    signature = request.headers.get("X-Hub-Signature-256","")
    body = await request.body()

    if not verify_signature(body, signature):
        return {"error": "Invalid_signature"}, 403
    

    if payload.get("action") not in ("opened", "synchronize"):
        return {"status":"ignored"}
    

    repo_name = payload["repository"]["full_name"]
    pr_number = payload["pull_request"]["number"]

    files = get_pr_files(repo_name, pr_number)
    review_comment = []

    for file in files:
        functions = extract_functions(file["patch"] or "")
        missing_docs = detect_missing_docstrings(functions)
        long_funcs = detect_long_functions(functions)


        if missing_docs:
            review_comment.append(f"'{file['filename']}' missing docstring in {','.join(missing_docs)}")

        if long_funcs:
            names = [f["name"] for f in long_funcs]
            review_comment.append(f"'{file['filename']}' consider splitting long functions : {','.join(names)}")


    final_review = "\n\n----\n\n".join(review_comment) if review_comment else "No issue found"
    post_review_comment(repo_name, pr_number, final_review)

    return {"status":"reviewed","comments_posted":len(review_comment)}


@app.get("/health")
def health():
    return{"status":"ok"}