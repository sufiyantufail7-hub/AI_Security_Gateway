# AI_Security_Gateway

## Credits

- **Pixegami** — Gemini API integration approach referenced from his tutorial:
  [Build a Gemini AI App in Python](https://youtu.be/uDUfZyNXFX0?si=PQqTn6Ygd3OaHOBj)
  The abstract `AIPlatform` interface pattern and Gemini client setup
  in `ai/gemini_interface.py` and `ai/gemini_ai.py` also rate limiting in 'throttling.py' were inspired by
  this video.

## Setup Instructions

### Prerequisites
Make sure you have the following installed before starting:
- Python 3.10 or higher
- Git

Check your Python version with: python --version

### 1. Clone the Repository
git clone https://github.com/sufiyantufail7-hub/AI_Security_Gateway.git
cd AI_Security_Gateway

### 2. Create a Virtual Environment
python -m venv .venv
Activate it:

- Windows: source .venv/bin/activate
- Mac/Linux: source .venv/bin/activate

You should see `(.venv)` appear at the start of your terminal line.
This means the virtual environment is active.

### 3. Install Dependencies
pip install -r requirements.txt

### 4. Download SpaCy Language Model

This step is separate from pip install and must be run manually: python -m spacy download en_core_web_lg

### 5. Set Up Environment Variables

Copy the example env file:
- Windows: copy .env.example .env
- Mac/Linux: cp .env.example .env

- Open the `.env` file and paste your Gemini API key:
GEMINI_API_KEY=your_gemini_api_key_here

To get a free Gemini API key:
1. Go to https://aistudio.google.com
2. Sign in with your Google account
3. Click **Get API Key**
4. Copy and paste it into your `.env` file

### 6. Run the Server
uvicorn main:app --reload
You should see this in your terminal:
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process

### 7. Test It Is Working

Open your browser and go to: http://127.0.0.1:8000
You should see:
```json
{"message": "API is Running"}
```

If you see that, everything is set up correctly.

then go to
http://127.0.0.1:8000/docs

go into chat and click try it out
you should see
```json
{"message": "prompt"}
```
replace prompt with your own prompt and it should work


