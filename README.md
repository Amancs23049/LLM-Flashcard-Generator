# LLM-Powered Flashcard Generator

This project is a Streamlit app that turns study material into flashcards using a lightweight built-in generator by default, with optional support for an API-based LLM.

Live app:

```text
https://flashai-streamlit.onrender.com
```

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
- requests
- beautifulsoup4
- Plotly

## Project Structure

```text
LLM_flashcard_generator-main/
  app.py
  requirements.txt
  readme.md
  utils/
  flashcard_decks/
```

Important: the runnable app files are inside the `LLM_flashcard_generator-main` folder.

## How to Run

### 1. Open the project folder

From PowerShell:

```powershell
cd "C:\Users\pande\OneDrive\Documents\LLM-PROJECT-main\LLM_flashcard_generator-main"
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

The deployed app is available at:

```text
https://flashai-streamlit.onrender.com
```

The free Render deployment uses temporary storage for saved decks, so saved deck files may disappear after a restart or redeploy.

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
cd "C:\Users\pande\OneDrive\Documents\LLM-PROJECT-main\LLM_flashcard_generator-main"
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
- Add persistent cloud storage for saved decks
