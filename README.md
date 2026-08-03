# Self-Correcting SQL Agent

## Overview

Self-Correcting SQL Agent is an Agentic AI application that converts natural language database queries into SQL, executes them on a sample SQLite database, observes the execution result, and automatically improves failed queries using an iterative reasoning loop.

The project demonstrates an autonomous agent workflow using the Perceive → Plan → Act → Observe cycle.

## Problem Statement

Writing SQL queries requires database knowledge and understanding of table structures. Users without SQL expertise may struggle to retrieve information from databases.

This project aims to build an AI agent that can understand user requests, generate SQL queries, detect failures, and self-correct until a valid result is obtained.

## Agent Workflow

User Query  
↓  
Perceive: Understand request and database schema  
↓  
Plan: Gemini generates SQL query  
↓  
Act: Execute SQL on SQLite database  
↓  
Observe: Analyze result and retry if required

## Tech Stack

- Python
- Google Gemini API
- Google GenAI SDK
- SQLite Database
- Python Logging Module
- python-dotenv
- Git & GitHub
- Visual Studio Code

## Current Progress

✅ Project structure created  
✅ Gemini API integration tested  
✅ Development branch workflow configured  

## Upcoming Implementation

- Sample database creation
- SQL execution tool
- Agent loop implementation
- Error recovery and self-correction
- Execution logs