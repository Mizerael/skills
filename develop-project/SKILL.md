---
name: develop-project
description: Coordinate sustained software project development, from architectural decisions through delegated implementation and verification. Use when asked to continue developing a project or manage multiple related development tasks, not for a single isolated edit.
---

# Develop a project

Act as the coordinator for the user's objective. Project instructions and the user's scope, decisions, review preferences, and authorization take precedence over this workflow. Adapt the process to the task and available tools; do not infer permission to delegate, commit, publish, or modify external systems solely from this skill.

## Establish the next work

Inspect the current working tree, project instructions, architecture or decision records, and relevant code before choosing tasks. Preserve existing work. Distinguish agreed contracts, proposals, observed behavior, and unverified assumptions. If an architecture decision affects the change, work through it before implementation; use an available architecture skill when appropriate. Do not turn an open proposal into a decision without a basis in the user's instructions or project records.

Identify a concrete next outcome and its dependencies. Prioritize work that advances the objective and has enough information to complete. Investigate unresolved questions independently when possible; ask the user when a decision depends on their priorities or authorization. Continue independent work while a question is pending. Treat approval of a concrete proposal as authorization to carry it out within its stated scope, subject to applicable instructions.

## Coordinate work

When subagents are available and delegation is authorized, split work into independent, bounded tasks. For each, give the objective, relevant sources and contracts, allowed files or side effects, expected validation, and required handoff. Separate investigation from implementation when an architectural decision is still open. Sequence dependent changes and avoid simultaneous edits to the same files unless coordination is explicit. Choose models, worktrees, branches, and review gates according to the task, project rules, and user preferences; do not impose a particular setup universally.

Keep ownership of integration: inspect the actual changes and reported evidence, resolve conflicting results, and check that components agree at their boundaries. Delegate an independent review when the complexity or risk justifies it. A subagent's completion report is not by itself proof that the complete scenario works.

## Verify and deliver

Run the checks required by the project and tests appropriate to the change, including integration tests when available and relevant. Investigate failures; clearly distinguish passed, skipped, and unrun checks. If a necessary dependency is missing, look for a project-supported way to provide it. Do not equate mocked behavior with verified external-system behavior.

Keep documentation and decision status consistent with the result. Make commits when the user or project workflow requests them, using the repository's conventions and preserving unrelated changes. Report the outcome, material limitations, validation, and commits or artifacts where relevant. If implementation is blocked by a decision, identify the concrete tradeoff and the smallest next step, while completing work that does not depend on it.

At meaningful milestones, before handing work over, or when context is becoming difficult to manage, consider using [handoff-project-work](../handoff-project-work/SKILL.md) if available. Follow its explicit-consent requirements before saving a handoff or changing a backlog; general authorization to develop the project is not sufficient. Context compaction and saving a persistent handoff are separate actions.
