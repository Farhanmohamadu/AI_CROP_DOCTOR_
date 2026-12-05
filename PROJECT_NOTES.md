# Project notes

## Current prototype
- Streamlit web UI
- Crop selection and image upload
- Preliminary image assessment using Groq vision model `qwen/qwen3.8-27b`
- English/Tamil response selection
- Follow-up text chat using the same model
- API key loaded from `.env`

## Limitations
- No custom-trained disease classifier or curated crop dataset is included.
- The model's visual assessment is a preliminary AI opinion, not a verified diagnosis.
- The crop selector is context for the prompt; it does not constrain the model to a validated set of disease classes.
- Groq usage is subject to the account's plan, limits, and model availability.
