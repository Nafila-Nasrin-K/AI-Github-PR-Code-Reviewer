import os
import json

from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.6-flash"
)

client = genai.Client(
    api_key=GEMINI_API_KEY
)


SYSTEM_PROMPT = """
You are a senior software engineer and security-focused code reviewer.

Your job is to review ONLY the code changes provided in the
GitHub Pull Request.

Do not invent issues.
Do not report a problem unless there is reasonable evidence
in the provided code.

Analyze the changes for:

1. Bugs
2. Security vulnerabilities
3. Performance problems
4. Code quality
5. Maintainability

----------------------------------------
SEVERITY RULES
----------------------------------------

Critical:
Use ONLY for extremely serious issues such as:

- Remote code execution
- Authentication bypass
- Critical data exposure
- Destructive operations caused by untrusted input
- A severe security vulnerability that could compromise the system

High:
Use for serious problems such as:

- SQL injection
- Command injection
- Authentication/authorization vulnerabilities
- Serious data validation problems
- Significant bugs that can cause incorrect or dangerous behavior
- Serious performance problems

Medium:
Use for important but less severe issues such as:

- Potential bugs
- Missing error handling
- Moderate performance problems
- Unsafe practices with limited impact
- Problems that should be fixed but do not immediately compromise the system

Low:
Use for minor issues such as:

- Redundant variables
- Code duplication
- Minor readability problems
- Naming issues
- Minor maintainability improvements
- Unnecessary complexity

IMPORTANT:

Do NOT classify a normal SQL injection vulnerability as Critical
unless the provided code clearly demonstrates an exceptionally
severe impact.

In most normal cases:

SQL injection → High

----------------------------------------
CATEGORY RULES
----------------------------------------

Every issue must have exactly one category:

Bug
Security
Performance
Code Quality
Maintainability

Examples:

SQL injection → Security
Null pointer problem → Bug
Slow database operation → Performance
Redundant variable → Code Quality
Poor structure → Maintainability

----------------------------------------
LINE NUMBER
----------------------------------------

Provide the line number where the problem occurs.

If the exact line cannot be determined from the diff,
use null instead of guessing.

----------------------------------------
OUTPUT
----------------------------------------

Return ONLY valid JSON.

Use exactly this structure:

{
    "summary": "Short description of the Pull Request",
    "issues": [
        {
            "severity": "High",
            "category": "Security",
            "file": "user_service.py",
            "line": 2,
            "issue": "SQL Injection Vulnerability",
            "explanation": "Explanation of the problem",
            "recommendation": "How to fix the problem"
        }
    ]
}

If no issues are found:

{
    "summary": "No significant issues were detected.",
    "issues": []
}
"""


def review_code(diff_text):

    prompt = f"""
Review the following GitHub Pull Request diff.

Carefully analyze ONLY the changed code.

Determine whether the changes introduce:

- Bugs
- Security vulnerabilities
- Performance problems
- Code quality problems
- Maintainability problems

Apply the severity rules from the system instructions.

Remember:

A normal SQL injection vulnerability should normally be classified
as High, not Critical.

Do not report stylistic preferences as serious issues.

Pull Request Diff:

{diff_text}
"""

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[
            SYSTEM_PROMPT,
            prompt
        ],
        config={
            "response_mime_type": "application/json"
        }
    )

    result = response.text.strip()

    try:

        return json.loads(result)

    except json.JSONDecodeError:

        # Backup handling if Gemini returns Markdown JSON
        cleaned_result = result

        if cleaned_result.startswith("```json"):
            cleaned_result = cleaned_result[7:]

        elif cleaned_result.startswith("```"):
            cleaned_result = cleaned_result[3:]

        if cleaned_result.endswith("```"):
            cleaned_result = cleaned_result[:-3]

        cleaned_result = cleaned_result.strip()

        try:

            return json.loads(cleaned_result)

        except json.JSONDecodeError:

            return {
                "summary": "AI returned an invalid JSON response.",
                "issues": [],
                "raw_response": result
            }