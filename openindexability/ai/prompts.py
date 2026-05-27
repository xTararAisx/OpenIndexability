"""Prompt templates for the optional AI layer."""

SUMMARY_PROMPT = """\
You are an SEO technical auditor. Summarize the following structured crawl issues.
Do not invent issues. Use only the evidence provided.

Return:
1. Executive summary
2. Top 5 priorities
3. Developer checklist
4. Non-technical explanation
5. Risks if ignored

Issues:
{issues_json}
"""
