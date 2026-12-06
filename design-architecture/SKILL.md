---
name: design-architecture
description:
  Help design or review software architecture when a decision involves
  component boundaries, contracts, state ownership, or behavior under failure.
  Use for design discussions, architecture diagrams, and recording decisions.
---

# Design architecture

Frame the decision in terms of a concrete scenario. Identify who needs what
guarantee, which constraints are already agreed, and what observation would
make one design preferable. For an existing system, read the relevant
implementation and decision records. For a proposed system, identify
assumptions that could change the choice. Continue the discussion in the user's
language.

## Work through the decision

Trace the scenario across the boundaries that matter. Name the component that
owns each consequential state change, the contract its callers rely on, and
what those callers can observe if the operation fails partway. For a boundary
that may change, identify which callers would have to change with it.

Trace the intended user outcome end to end, including the capabilities needed
to finish it. Check that each intermediate result preserves the information and
guarantees required by the next step; an isolated component or passing test is
not evidence that the overall scenario works. When planning incremental work,
identify its dependencies and how each slice connects to the final design;
label incomplete behavior and temporary constraints explicitly.

For consequential state changes, consider the relevant lifecycle as a whole:
initial setup, normal use, cancellation, failure partway through, retry,
restart, recovery and cleanup. Establish what persists, who owns it, and how
partial or uncertain outcomes are detected and handled. Use concrete failure
scenarios and checks appropriate to the risk; do not assume that an existing
helper or an error return establishes these guarantees. Consider compatibility
with existing data and callers before choosing a new representation or contract.

Compare viable options on the same scenario. Explain the consequence that
favors the proposed choice and the cost the team would accept. A
straightforward choice may only need a sentence. Ask about a tradeoff when it
depends on a user priority that the available evidence cannot settle.

For example, if a worker can crash after charging a customer but before
acknowledging a queued job, trace the redelivery. Identify which component owns
the charge identity and whether the payment interface honors that identity on
retry. If that guarantee is uncertain, repeat the request with the same key in
a test environment and inspect the recorded charges. Two charges would rule out
relying on that interface alone for duplicate protection.

## Choose the view that answers the question

| Question | View | What the reader should be able to identify |
| --- | --- | --- |
| Who depends on whom? | Component | Boundaries, named contracts, and the consumer and provider of each contract |
| Where does it run? | Deployment | Hosts, processes, storage, and network endpoints |
| What crosses a boundary? | Data flow | Sources, destinations, and the data or control information exchanged |
| What happens during an interaction? | Sequence | Participants, ordering, and the relevant success or failure paths |
| Which transitions are allowed? | State | States, triggering events, and conditions for a transition |

Use a diagram when it clarifies the question. Keep names consistent across
views. Read existing diagram source when examining relationships and inspect
the rendered image when checking visual layout.

## Close the discussion

Give the outcome its actual status. A proposal needs its rationale, an agreed
decision needs its scope, and a claim about observed behavior needs its
evidence. If a material question remains open, describe the smallest check that
would resolve it and how the result would affect the choice.

Before implementation, distinguish settled contracts from assumptions and
identify the scenarios that would demonstrate the intended outcome, including
the relevant failure and recovery paths. Resolve material uncertainties that
would change the design first; use proportionate detail and leave room to revise
the design when new evidence emerges.

Keep discussion in the conversation until the user asks to record or implement
the result. When recording it, follow the project's architecture conventions,
update the relevant artifact, and preserve the distinction between design
intent and verified behavior.
