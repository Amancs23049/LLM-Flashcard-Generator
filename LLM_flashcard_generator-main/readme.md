# LLM-Powered Flashcard Generator

This project is a Streamlit app that turns study material into flashcards using a lightweight built-in generator by default, with optional support for an API-based LLM.

You can:
- upload `.pdf`, `.txt`, or `.docx` files
- paste notes directly into the app
- extract text from a URL
- generate flashcards automatically
- study, quiz yourself, and review analytics
- export decks as JSON, CSV, PDF, or Anki packages

## Tech Stack

- Python
- Streamlit
- PyPDF2
- python-docx
- Plotly

## Project Structure

```text
LLM_flashcard_generator-main/
  LLM_flashcard_generator-main/
    app.py
    requirements.txt
    readme.md
    utils/
    flashcard_decks/
```

Important: the runnable app files are inside the inner `LLM_flashcard_generator-main` folder.

## How to Run

### 1. Open the project folder

From PowerShell:

```powershell
cd "C:\Users\pande\OneDrive\Desktop\LLM_flashcard_generator-main\LLM_flashcard_generator-main"
```

### 2. Create a virtual environment

```powershell
py -m venv venv
```

### 3. Activate the virtual environment

```powershell
.\venv\Scripts\activate
```

### 4. Install dependencies

```powershell
py -m pip install -r requirements.txt
```

### 5. Start the app

```powershell
py -m streamlit run app.py
```

After that, open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

## Deploy on Render

This repo includes a `render.yaml` blueprint for deployment.

Live app:

```text
https://flashai-streamlit.onrender.com
```

### Option 1: Blueprint deploy

1. Push this repository to GitHub.
2. In Render, choose **New +** -> **Blueprint**.
3. Select the GitHub repository.
4. Render will read `render.yaml` from the repo root and deploy the Streamlit service.

### Option 2: Manual web service

If you create the service manually, use:

```text
Root Directory: LLM_flashcard_generator-main
Runtime: Python
Build Command: pip install -r requirements.txt
Start Command: streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true
```

For saved decks to persist after deploys/restarts, add a persistent disk mounted at:

```text
/var/data
```

And add this environment variable:

```text
FLASHCARD_STORAGE_DIR=/var/data/flashcard_decks
```

The Render blueprint uses the lightweight `heuristic` backend so the app starts reliably without downloading a local ML model. For higher-quality generated flashcards, add the API environment variables below in Render.

## LLM Options

By default, the app uses:

```text
LLM_BACKEND=heuristic
```

For higher-quality cards, use any OpenAI-compatible chat completions API:

```text
LLM_BACKEND=api
LLM_API_KEY=your_api_key
LLM_API_BASE_URL=https://api.openai.com/v1
LLM_MODEL=gpt-4o-mini
```

`LLM_API_BASE_URL` and `LLM_MODEL` can be changed for another OpenAI-compatible provider.

## Supported Inputs

- PDF files
- TXT files
- DOCX files
- Raw pasted text
- Web page URLs

## Main Features

- Generate flashcards from learning material
- Save decks locally
- Review cards in study mode
- Take quizzes generated from saved cards
- Track deck analytics
- Export decks for reuse

## Troubleshooting

### `requirements.txt` not found

You are probably running commands from the outer folder instead of the inner app folder.

Use:

```powershell
cd "C:\Users\pande\OneDrive\Desktop\LLM_flashcard_generator-main\LLM_flashcard_generator-main"
```

### `streamlit` is not recognized

Use:

```powershell
py -m streamlit run app.py
```

### Generated cards are basic

The default `heuristic` backend is designed for reliable deployment. Set `LLM_BACKEND=api` with API credentials for better card quality.

## Screenshots

Sample screenshots are included in the repository for UI preview.

## Future Improvements

- Add better duplicate-question filtering
- Support more export formats and customization
- Improve generation quality for longer source text
- Add deployment instructions for Streamlit Cloud or Hugging Face Spaces
