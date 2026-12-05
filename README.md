# AI Crop Doctor — Groq API Prototype

A Streamlit web prototype for preliminary crop-image screening and follow-up farmer questions, using Groq's vision-capable Qwen model.

## Requirements
- Windows 10/11
- Python 3.10 or newer
- A Groq API key from https://console.groq.com/keys

## Run on Windows / VS Code
1. Extract this ZIP.
2. Open the extracted `AI_Crop_Doctor_Groq` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Run:
   ```powershell
   .\run.bat
   ```
5. The first run creates `.venv`, installs dependencies, and copies `.env.example` to `.env`.
6. Open `.env` in VS Code and replace the placeholder with your own key:
   ```env
   GROQ_API_KEY=your_real_groq_key
   VISION_MODEL=qwen/qwen3.8-27b
   ```
7. Save `.env`, stop the app with `Ctrl+C` if it is running, then run:
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```
8. Visit http://localhost:8501

## Important
- Never share your API key or commit `.env` to GitHub.
- Groq free access, if available for your account/model, is subject to rate limits and model availability. It is not unlimited or guaranteed free.
- The app sends the uploaded image to Groq for analysis.
- This is a hackathon prototype, not a trained/validated crop disease classifier. AI predictions can be wrong. Confirm important treatment decisions with a local agricultural extension officer.
- Do not rely on the app for pesticide dosage or chemical application instructions.
