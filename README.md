# FakeGuard

FakeGuard is an AI-based fake news detection tool.

## Setup

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Or `venv\Scripts\activate` on Windows
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure Environment Variables:
   - Copy `.env.example` to `.env` and fill in your API keys.
   - `NEWSDATA_API_KEY`: NewsData.io
   - `GROQ_API_KEY`: Groq API
   - `X_BEARER_TOKEN`: X (Twitter) API Bearer Token

## Run

1. Start the Flask server:
   ```bash
   python app.py
   ```

2. Open your browser and go to:
   http://localhost:5000

## Usage

- Paste a suspicious headline, social media post, or text into the input box.
- Click "Verify Claim".
- View the verdict, confidence score, and analysis.
