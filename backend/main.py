from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from github_service import fetch_pull_request
from ai_reviewer import review_code

from database import (SessionLocal,ReviewHistory)


app = FastAPI(
    title="AI GitHub PR Code Reviewer"
)


class PRRequest(BaseModel):
    pr_url: str


@app.get("/")
def home():

    return {
        "message": "AI GitHub PR Code Reviewer API is running"
    }


@app.post("/review-pr")
def review_pull_request(request: PRRequest):

    try:

        # Step 1: Fetch PR
        pr_data = fetch_pull_request(
            request.pr_url
        )

        # Step 2: Prepare diff
        diff_parts = []

        for file in pr_data["files"]:

            filename = file.get(
                "filename",
                "unknown"
            )

            patch = file.get(
                "patch",
                ""
            )

            if patch:

                diff_parts.append(
                    f"""
FILE: {filename}

{patch}
"""
                )

        diff_text = "\n".join(diff_parts)

        if not diff_text:

            raise HTTPException(
                status_code=400,
                detail="No code diff available for this PR."
            )

        # Prevent extremely large requests
        diff_text = diff_text[:30000]

        # Step 3: Send code to AI
        ai_review = review_code(
            diff_text
        )
        # ------------------------------------------
        # Save review to database
        # ------------------------------------------

        issues = ai_review.get(
            "issues",
            []
        )


        critical_count = sum(
            1
            for issue in issues
            if issue.get("severity") == "Critical"
        )


        high_count = sum(
            1
            for issue in issues
            if issue.get("severity") == "High"
        )


        medium_count = sum(
            1
            for issue in issues
            if issue.get("severity") == "Medium"
        )


        low_count = sum(
            1
            for issue in issues
            if issue.get("severity") == "Low"
        )


        database = SessionLocal()


        try:

            review_record = ReviewHistory(

                pr_number=pr_data["pr_number"],

                repository=(
                    f"{pr_data['owner']}/"
                    f"{pr_data['repo']}"
                ),

                pr_title=pr_data["title"],

                author=pr_data["author"],

                pr_url=pr_data["html_url"],

                files_changed=len(
                    pr_data["files"]
                ),

                lines_added=sum(
                    file.get("additions", 0)
                    for file in pr_data["files"]
                ),

                lines_deleted=sum(
                    file.get("deletions", 0)
                    for file in pr_data["files"]
                ),

                total_issues=len(issues),

                critical_count=critical_count,

                high_count=high_count,

                medium_count=medium_count,

                low_count=low_count,

                review_summary=ai_review.get(
                    "summary",
                    ""
                )
            )


            database.add(
                review_record
            )

            database.commit()


        finally:

            database.close()


                

        # Step 4: Return result
        return {
            "pr_number": pr_data["pr_number"],
            "title": pr_data["title"],
            "author": pr_data["author"],
            "html_url": pr_data["html_url"],
            "files_changed": len(pr_data["files"]),
            "additions": sum(
                file.get("additions", 0)
                for file in pr_data["files"]
            ),
            "deletions": sum(
                file.get("deletions", 0)
                for file in pr_data["files"]
            ),
            "review": ai_review
        }

    except HTTPException:

        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )