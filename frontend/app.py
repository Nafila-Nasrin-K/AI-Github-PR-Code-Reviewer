import requests
import streamlit as st


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BACKEND_URL = "http://127.0.0.1:8000/review-pr"


st.set_page_config(
    page_title="AI GitHub PR Code Reviewer",
    page_icon="🤖",
    layout="wide"
)


# --------------------------------------------------
# Header
# --------------------------------------------------

st.title("🤖 AI GitHub Pull Request Code Reviewer")

st.write(
    "Enter a GitHub Pull Request URL and let AI analyze "
    "the code changes for bugs, security, performance, "
    "and code-quality issues."
)


# --------------------------------------------------
# PR URL Input
# --------------------------------------------------

pr_url = st.text_input(
    "GitHub Pull Request URL",
    placeholder="https://github.com/user/project/pull/25"
)


# --------------------------------------------------
# Review Button
# --------------------------------------------------

if st.button("🔍 Review Pull Request"):

    if not pr_url:

        st.warning(
            "Please enter a GitHub Pull Request URL."
        )

    else:

        with st.spinner(
            "Fetching PR and analyzing code..."
        ):

            try:

                # Send request to FastAPI
                response = requests.post(
                    BACKEND_URL,
                    json={
                        "pr_url": pr_url
                    },
                    timeout=120
                )

                # ------------------------------------------
                # Error handling
                # ------------------------------------------

                if response.status_code != 200:

                    try:

                        error_message = response.json().get(
                            "detail",
                            "Something went wrong."
                        )

                    except Exception:

                        error_message = response.text

                    st.error(error_message)

                else:

                    # Get API response
                    data = response.json()

                    st.success(
                        "Pull Request reviewed successfully! 🎉"
                    )

                    # ------------------------------------------
                    # Pull Request Information
                    # ------------------------------------------

                    st.header("📋 Pull Request")

                    st.subheader(
                        f"#{data['pr_number']} — {data['title']}"
                    )

                    st.write(
                        f"**Author:** `{data['author']}`"
                    )

                    st.write(
                        f"**PR:** {data['html_url']}"
                    )

                    # ------------------------------------------
                    # PR Statistics
                    # ------------------------------------------

                    st.subheader("📊 PR Statistics")

                    col1, col2, col3 = st.columns(3)

                    with col1:

                        st.metric(
                            "Files Changed",
                            data["files_changed"]
                        )

                    with col2:

                        st.metric(
                            "Lines Added",
                            data["additions"]
                        )

                    with col3:

                        st.metric(
                            "Lines Deleted",
                            data["deletions"]
                        )

                    # ------------------------------------------
                    # AI Review
                    # ------------------------------------------

                    review = data.get(
                        "review",
                        {}
                    )

                    st.header("🤖 AI Code Review")

                    # ------------------------------------------
                    # Summary
                    # ------------------------------------------

                    st.subheader("📝 Summary")

                    st.write(
                        review.get(
                            "summary",
                            "No summary available."
                        )
                    )

                    # ------------------------------------------
                    # Issues
                    # ------------------------------------------

                    issues = review.get(
                        "issues",
                        []
                    )

                    # ------------------------------------------
                    # Count severities
                    # ------------------------------------------

                    critical_count = 0
                    high_count = 0
                    medium_count = 0
                    low_count = 0

                    for issue in issues:

                        severity = issue.get(
                            "severity",
                            ""
                        ).lower()

                        if severity == "critical":

                            critical_count += 1

                        elif severity == "high":

                            high_count += 1

                        elif severity == "medium":

                            medium_count += 1

                        elif severity == "low":

                            low_count += 1

                    # ------------------------------------------
                    # Count categories
                    # ------------------------------------------

                    security_count = 0
                    bug_count = 0
                    performance_count = 0
                    quality_count = 0
                    maintainability_count = 0

                    for issue in issues:

                        category = issue.get(
                            "category",
                            ""
                        ).lower()

                        if category == "security":

                            security_count += 1

                        elif category == "bug":

                            bug_count += 1

                        elif category == "performance":

                            performance_count += 1

                        elif category == "code quality":

                            quality_count += 1

                        elif category == "maintainability":

                            maintainability_count += 1

                    # ------------------------------------------
                    # Severity Dashboard
                    # ------------------------------------------

                    st.subheader("🚦 Severity Summary")

                    col1, col2, col3, col4, col5 = st.columns(5)

                    with col1:

                        st.metric(
                            "🔴 Critical",
                            critical_count
                        )

                    with col2:

                        st.metric(
                            "🟠 High",
                            high_count
                        )

                    with col3:

                        st.metric(
                            "🟡 Medium",
                            medium_count
                        )

                    with col4:

                        st.metric(
                            "🔵 Low",
                            low_count
                        )

                    with col5:

                        st.metric(
                            "🔎 Total",
                            len(issues)
                        )

                    # ------------------------------------------
                    # Category Dashboard
                    # ------------------------------------------

                    st.subheader("📂 Issue Categories")

                    col1, col2, col3, col4, col5 = st.columns(5)

                    with col1:

                        st.metric(
                            "🔐 Security",
                            security_count
                        )

                    with col2:

                        st.metric(
                            "🐛 Bugs",
                            bug_count
                        )

                    with col3:

                        st.metric(
                            "⚡ Performance",
                            performance_count
                        )

                    with col4:

                        st.metric(
                            "🧹 Code Quality",
                            quality_count
                        )

                    with col5:

                        st.metric(
                            "🔧 Maintainability",
                            maintainability_count
                        )

                    # ------------------------------------------
                    # Issue Details
                    # ------------------------------------------

                    st.subheader(
                        f"🔎 Detailed Findings ({len(issues)})"
                    )

                    if not issues:

                        st.success(
                            "No issues were detected! 🎉"
                        )

                    else:

                        for index, issue in enumerate(
                            issues,
                            start=1
                        ):

                            severity = issue.get(
                                "severity",
                                "Unknown"
                            )

                            category = issue.get(
                                "category",
                                "Unknown"
                            )

                            # ----------------------------------
                            # Severity box
                            # ----------------------------------

                            if severity == "Critical":

                                st.error(
                                    f"🔴 {severity} — {category}"
                                )

                            elif severity == "High":

                                st.warning(
                                    f"🟠 {severity} — {category}"
                                )

                            elif severity == "Medium":

                                st.warning(
                                    f"🟡 {severity} — {category}"
                                )

                            else:

                                st.info(
                                    f"🔵 {severity} — {category}"
                                )

                            # ----------------------------------
                            # Details
                            # ----------------------------------

                            st.write(
                                f"### Issue #{index}"
                            )

                            st.write(
                                f"**File:** "
                                f"`{issue.get('file', 'Unknown')}`"
                            )

                            st.write(
                                f"**Line:** "
                                f"`{issue.get('line', 'N/A')}`"
                            )

                            st.write(
                                f"**Problem:** "
                                f"{issue.get('issue', '')}"
                            )

                            st.write(
                                f"**Explanation:** "
                                f"{issue.get('explanation', '')}"
                            )

                            st.write(
                                f"**Recommendation:** "
                                f"{issue.get('recommendation', '')}"
                            )

                            st.divider()


            # ----------------------------------------------
            # Connection error
            # ----------------------------------------------

            except requests.exceptions.ConnectionError:

                st.error(
                    "Could not connect to FastAPI. "
                    "Make sure the backend is running."
                )


            # ----------------------------------------------
            # Timeout error
            # ----------------------------------------------

            except requests.exceptions.Timeout:

                st.error(
                    "The request took too long. "
                    "Please try again."
                )


            # ----------------------------------------------
            # Other errors
            # ----------------------------------------------

            except Exception as e:

                st.error(
                    f"Unexpected error: {str(e)}"
                )