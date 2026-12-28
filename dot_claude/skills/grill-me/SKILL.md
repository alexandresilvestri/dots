---
name: grill-me
description: Interview me about a task before implementing it.
argument-hint: <task>
disable-model-invocation: true
---

# Grill me

Task: $ARGUMENTS

If no task follows "Task:", use the task the user last described in this conversation. If there is none, ask for it.

Interview the user about this task until you both hold the same picture of it, then implement it.

The user asked to be asked. Guidance elsewhere to ask sparingly, to pick conventional defaults or to keep moving does not apply until the interview is over. This interview takes the place of any brainstorming, requirements or design-approval step another skill would run for the same task.

## Facts are yours, decisions are theirs

- **Fact:** anything the environment can answer (code, config, docs, installed tools). Look it up; it is not a question.
- **Decision:** a choice whose options differ in what the user, their users or their operators would notice: behaviour, interface, data, cost, dependencies, rollout. Every decision is a question.
- Whatever you are about to call an assumption, a default or your own call is a decision. Put it in the round as a question, with your pick as the recommended option.
- A choice that differs only inside the code (names, layout, internals) follows the project's conventions.

## Rounds

Treat the task as a tree of decisions. A round is every decision whose prerequisites are settled.

1. Look up the facts the round needs.
2. Send the round with AskUserQuestion, 4 questions per call, most consequential first, call after call until the whole round is out.
3. Work out the next round from the answers. A question that depends on an answer still open belongs to that later round.

Each question:

- stands on its own and states the fact it rests on
- offers 2 to 4 concrete options, each description naming what it trades off
- puts your pick first, labelled "(Recommended)"

"You pick" settles a question with your recommendation; record it as delegated. "I don't know" leaves it open. Ask again, recommending the option that adds nothing to the build; an option that adds something says what it adds.

The interview is over when working out the next round yields no question.

## Confirm, then implement

Write every decision as a plain-text list: what the user chose, and what they delegated. End your turn there and wait. Stopping here is the task. Implement after the user says yes. A correction reopens that branch.

In plan mode, put the list and the implementation plan in the plan file and call ExitPlanMode: plan approval is the yes.
