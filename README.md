# SQL Agent

A simple Agentic AI application that converts natural language business questions into safe MySQL queries.

The application uses LangChain, LangGraph, Groq, FastAPI, Streamlit, MySQL, SQLGlot, and LangSmith.

---

## Features

- Ask business questions in natural language
- Convert natural language into MySQL queries
- Read the real MySQL database schema dynamically
- Validate SQL before execution
- Allow only safe SELECT and WITH queries
- Block dangerous SQL operations
- Retry and repair invalid SQL
- Execute queries on MySQL
- Display generated SQL
- Display database results
- Generate a readable business answer
- Track SQL execution time
- LangSmith tracing support
- Streamlit frontend
- FastAPI backend

---

## Tech Stack

### Backend

- Python
- FastAPI
- LangChain
- LangGraph
- Groq LLM

### Database

- MySQL
- SQLAlchemy
- PyMySQL

### Safety

- SQLGlot
- Prompt Injection Guard
- Read-only database access

### Frontend

- Streamlit

### Observability

- LangSmith
- Python Logging

### Testing

- Pytest
- FastAPI TestClient

---

## Architecture

```text
User
  |
  v
Streamlit
  |
  v
FastAPI
  |
  v
LangGraph
  |
  +--> Input Guard
  |
  +--> Schema Reader
  |
  +--> SQL Generator
  |
  +--> SQL Validator
  |
  +--> SQL Executor
  |
  +--> SQL Repair
  |
  +--> Answer Generator
  |
  v
MySQL# sql_agent
