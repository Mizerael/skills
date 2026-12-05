---
name: review-student-code-quality
description: Review a student's programming submission for correctness, requirements, code quality, and opportunities for oral follow-up. Use for student code reviews, including repositories, patches, notebooks, and archives; use review-student-code for evidence of AI assistance.
---

# Review student code quality

Assess the submission against the assignment and available starter material. Inspect the relevant implementation and its callers, configuration, templates, and tests as needed; trace important behavior end to end. Compare with starter files and history where available. Distinguish student changes from inherited material and unknown provenance, including code that becomes unused because of a later change. State missing assignment context or other limits that affect the assessment.

Identify consequential behavior defects, unmet requirements, and maintainability issues such as unused code, misleading names, duplication, and unnecessary complexity. Prioritize by practical impact; distinguish actual defects from improvements and environment-dependent concerns. Do not infer AI use or authorship from code quality. If the user also asks about AI assistance, apply the separate review-student-code skill when available and present its conclusions separately.

Apply the language's relevant standards and the project's stated conventions, distinguishing requirements from optional style preferences. When feasible, use the project's configured linters, type checkers, and language-server diagnostics, or suitable available tools for the language (for example, Ruff and ty for Python). Respect the project's language and dependency versions and configuration. Treat diagnostics as leads: inspect the code and context before reporting them, and distinguish real defects from tool limitations or false positives. Report which checks ran and which were unavailable; do not imply a check ran merely because a tool was considered.

For each substantive finding, cite its precise location, describe a concrete trigger and effect, and state whether it was reproduced, inferred by reading code, or depends on an unverified condition. Check relevant callers and framework behavior before calling something unused or broken. Run suitable existing checks or focused reproductions when feasible; report failures and unavailable dependencies accurately. Do not claim comprehensive coverage from a partial review. Avoid changing the student's work unless asked.

Present the most important findings first and identify what was checked and what could not be verified. When useful, suggest neutral oral questions or a small code change grounded in the submission to assess present understanding. Leave grading decisions to the instructor.
