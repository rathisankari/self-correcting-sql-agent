# Project Overview

## Assignment Context

This project is the **Cycle 1 (Agent Loop)** submission for the Agentic AI
Skill-Building Assignment, a placement-cell track covering six agentic-AI
topics over 90 days. Topics 1-4 (Agent Loop, MCP Server, Multi-agent
Orchestration, A2A Protocol) are compulsory.

## Problem Statement

Writing SQL requires technical knowledge that many users don't have. Even
for users who do know SQL, translating a plain-English question into a
correct query — especially against an unfamiliar schema — takes trial and
error: write a query, run it, notice it's wrong or broken, fix it, run it
again.

This project automates that trial-and-error cycle. Given a natural-language
question, the agent:
1. Reads the database schema to understand what data is available
2. Asks an LLM to generate a SQL query for the question
3. Executes the query
4. If it fails (bad SQL, missing column, zero results), feeds the error back
   to the LLM and asks it to try again — up to a fixed limit
5. Returns the first successful, non-empty result

## Objective

Demonstrate a working **agent loop** — not a single LLM call, but a system
that perceives its environment, plans an action via a real LLM, acts on that
plan, observes the outcome, and adapts on failure, within a bounded number
of attempts.

## Scope

**In scope:**
- Natural language → SQL for `SELECT` (read-only) queries
- A single, local SQLite sample database
- Automatic retry with error context on failure

**Out of scope (by design, to keep the demo safe and evaluable):**
- Write operations (`INSERT`/`UPDATE`/`DELETE`)
- Multi-table joins beyond what the sample schema supports
- Authentication / multi-user access

## Tech Stack

| Component | Choice | Why |
|---|---|---|
| Language | Python 3 | Matches capstone stack, easy to demo |
| LLM | Google Gemini API (`gemini-3.6-flash`) | Free tier, no credit card required, sufficient quality for SQL generation |
| Database | SQLite | Zero-setup, file-based, reproducible for any evaluator |
| SDK | `google-genai` (official Google GenAI Python SDK) | Current recommended library for the Gemini Developer API |

## Deliverables (per assignment Section 2)

- [x] GitHub repository with incremental commit history
- [x] README with problem statement, architecture, setup, sample input/output
- [ ] 3-5 minute demo video
- [x] One-page architecture diagram
- [ ] Live viva-voce

## Repository Structure

```
self-correcting-sql-agent/
├── agent/       — agent loop logic (perceive/plan/act/observe)
├── database/    — DB schema + initialization script
├── docs/        — this documentation set
├── logs/        — generated run logs (JSON), one per execution
├── prompts/     — LLM prompt templates used in the Plan stage
├── tests/       — automated tests, incl. failure-recovery proof
├── main.py      — entry point
├── requirements.txt
└── README.md
```
