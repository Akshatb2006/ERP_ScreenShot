# Oracle ERP Screenshot Matching & Description System

A standalone backend system to analyze Oracle ERP screenshots, match them against a template library, and generate detailed descriptions.

## Features

- **Screenshot Upload**: API to upload and validate screenshots.
- **Embedding Generation**: Vector embeddings for screenshots.
- **Template Matching**: Cosine similarity matching against a known database of ERP screens.
- **OCR & Description**: Fallback to OCR and AI-driven description if no match is found.
- **Auto-Process Pipeline**: Single endpoint for end-to-end processing.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure `.env`:
   Copy `.env.example` (if exists) or use the provided `.env` template.

3. Run the server:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

## Folder Structure

Follows a clean, SOLID-compliant architecture.
