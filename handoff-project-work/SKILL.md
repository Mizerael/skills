---
name: handoff-project-work
description: Prepare and, with user consent, save a project work handoff and update its existing backlog so work can resume later. Use at a development-cycle boundary, before context compaction, or when transferring unfinished work.
---

# Handoff project work

Prepare a concise, actionable account of the work and its remaining tasks. A handoff supplements the project's authoritative records; it is not a transcript of the conversation.

## Find the right destination

Consult the project's instructions and available context to identify its established backlog and handoff locations. These might be issue trackers, connected applications, an Obsidian vault, files in a repository, or several sources with distinct roles. Use available connectors to inspect their conventions when appropriate. Respect their status vocabulary, required fields, relationships, and links; update existing records rather than creating duplicates. When multiple sources exist, identify the project's authoritative source for each kind of information.

If no destination is established, ask the user where to save it rather than silently creating a permanent backlog. If a destination is unavailable, state what could not be updated and prepare the handoff in the conversation. Do not silently fall back to another persistent or external destination.

## Consent and data boundaries

Before creating or changing backlog records, handoff notes, or any other persistent record, identify the exact destination, intended recipients or visibility, and the content to be saved; make these concrete and reviewable to the user. Write only with the user's explicit consent covering that destination and type of information. General permission to develop a project, access to an integration, or the existence of a local file does not itself authorize these writes. Existing explicit consent remains valid within its stated scope; do not ask again for each update if the user has already authorized ongoing updates there. If the content, destination, recipients, or data transfer falls outside that scope, obtain explicit consent before writing.

Follow applicable organizational instructions and data-handling restrictions. Do not transfer information between systems without authorization for that transfer. Include only what is needed to resume work; avoid secrets and unnecessary sensitive data. When consent is absent, present the proposed content in the conversation and do not save it elsewhere. If consent is required, explain that this skill requires it and identify the instruction and destination when asking.

## Prepare and resume

Record the objective, completed outcomes, unfinished tasks and dependencies, status and blockers, agreed decisions versus proposals, relevant links, current changes or commits, validation and its limitations, and the next concrete action. Adapt detail to the actual project and its conventions. Verify current repository and source state before reporting it. On resumption, recheck the sources and working tree: a handoff may have become stale.

Consider a handoff at meaningful milestones, before transfer or ending a development cycle, and when the context is becoming difficult to manage. Do not update persistent records after every minor change. Context compaction is separate from persistent storage: use the environment's mechanism when available and appropriate, without claiming a manual compaction control or a remaining-context measurement that is not available. Persistent handoffs and backlog updates still require the consent described above.
