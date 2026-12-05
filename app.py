import os
import base64
from io import BytesIO

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image

load_dotenv()

st.set_page_config(page_title="AI Crop Doctor", page_icon="🌱", layout="wide")

st.markdown("""
<style>
.hero {
  background: linear-gradient(110deg,#104d36,#218653);
  padding: 28px 32px; border-radius: 18px; color: white; margin-bottom: 22px;
}
.hero h1 { color:white; margin:0; font-size:2.5rem; }
.hero p { margin:8px 0 0 0; }
.small-note { color:#aeb8b1; font-size:0.9rem; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🌱 AI Crop Doctor</h1>
  <p>Crop disease screening and farmer-friendly agricultural guidance</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("About this prototype")
    st.write("Upload a crop/leaf photo to get a preliminary AI assessment, then ask follow-up questions.")
    st.divider()
    language = st.selectbox("Response language", ["English", "Tamil"])
    st.caption("For hackathon demonstration. Not a substitute for an agricultural expert.")
    st.divider()
    st.caption("AI provider: Groq")
    key_present = bool(os.getenv("GROQ_API_KEY", "").strip())
    st.write("Groq API key:", "Configured" if key_present else "Not configured")

api_key = os.getenv("GROQ_API_KEY", "").strip()
model = os.getenv("VISION_MODEL", "qwen/qwen3.8-27b").strip()

if not api_key:
    st.error("Groq API key not found. Add GROQ_API_KEY to your .env file, save it, and restart this app.")
    st.code("GROQ_API_KEY=your_groq_api_key_here\nVISION_MODEL=qwen/qwen3.8-27b", language="text")
    st.stop()

client = OpenAI(api_key=api_key, base_url="https://api.groq.com/openai/v1")

def image_to_data_url(image: Image.Image) -> str:
    image = image.convert("RGB")
    image.thumbnail((1400, 1400))
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=88)
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{encoded}"

if "diagnosis" not in st.session_state:
    st.session_state.diagnosis = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "image_data_url" not in st.session_state:
    st.session_state.image_data_url = None
if "crop_name" not in st.session_state:
    st.session_state.crop_name = "Not specified"

left, right = st.columns([1, 1], gap="large")
with left:
    st.subheader("1. Upload crop image")
    crop = st.selectbox("Select crop (optional)", ["Tomato", "Potato", "Rice", "Maize", "Chilli / Pepper", "Other / Not sure"])
    uploaded = st.file_uploader("Choose a clear photo of the leaf or plant", type=["jpg", "jpeg", "png", "webp"])
    if uploaded:
        try:
            img = Image.open(uploaded)
            st.image(img, caption="Uploaded crop image", use_container_width=True)
            new_image_url = image_to_data_url(img)
            if new_image_url != st.session_state.image_data_url:
                st.session_state.image_data_url = new_image_url
                st.session_state.crop_name = crop
                st.session_state.diagnosis = ""
                st.session_state.chat_history = []
        except Exception as exc:
            st.error(f"Could not open this image: {exc}")

    analyze = st.button("🔍 Analyse crop image", type="primary", use_container_width=True, disabled=not bool(uploaded))

with right:
    st.subheader("2. AI assessment")
    if analyze and st.session_state.image_data_url:
        lang = "Tamil" if language == "Tamil" else "English"
        prompt = f"""
You are a cautious agricultural information assistant. Review the attached image for a preliminary crop-health assessment.
Crop selected by user: {crop}.
Respond in {lang}. Use clear headings:
1. What is visible in the image
2. Possible disease or issue (say uncertain if image is insufficient; do not overclaim)
3. Confidence (Low/Medium only unless unmistakable)
4. Visible symptoms and possible causes
5. Safe immediate steps
6. Prevention
7. What extra photo/details would help confirm it
Do not invent pesticide names, chemical dosages, or guaranteed cures. Encourage confirmation with a local agricultural extension officer for serious cases. If the image does not show a leaf or plant clearly, say so.
"""
        with st.spinner("Groq vision model is examining your image..."):
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": st.session_state.image_data_url}}
                    ]}],
                    temperature=0.3,
                    max_tokens=1200,
                )
                st.session_state.diagnosis = response.choices[0].message.content or "No assessment was returned."
                st.session_state.chat_history = []
            except Exception as exc:
                st.error(f"Groq API request failed: {exc}")

    if st.session_state.diagnosis:
        st.markdown(st.session_state.diagnosis)
    else:
        st.info("Your diagnosis report will appear here after analysis.")

st.divider()
st.subheader("3. Ask the AI assistant")
if not st.session_state.image_data_url:
    st.caption("Upload an image first. After analysis, you can ask follow-up questions.")
else:
    for item in st.session_state.chat_history:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
    question = st.chat_input("Example: How can I prevent this problem?")
    if question:
        st.session_state.chat_history.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)
        language_name = "Tamil" if language == "Tamil" else "English"
        system_context = (
            f"You are a cautious, farmer-friendly crop information assistant. Answer in {language_name}. "
            "Use the uploaded crop image and preliminary assessment as context. Do not claim certainty, "
            "do not invent pesticide dosages or product names, and recommend local agricultural expert "
            "confirmation when appropriate. Give practical, low-risk steps."
        )
        messages = [{"role": "system", "content": system_context}]
        if st.session_state.diagnosis:
            messages.append({"role": "assistant", "content": "Preliminary image assessment:\n" + st.session_state.diagnosis})
        messages.extend(st.session_state.chat_history[-10:])
        with st.chat_message("assistant"):
            with st.spinner("Preparing an answer..."):
                try:
                    answer = client.chat.completions.create(
                        model=model, messages=messages, temperature=0.4, max_tokens=800
                    ).choices[0].message.content or "I could not generate a response."
                    st.markdown(answer)
                    st.session_state.chat_history.append({"role": "assistant", "content": answer})
                except Exception as exc:
                    st.error(f"Groq chat request failed: {exc}")

st.caption("Prototype notice: AI output can be wrong. This demo is not a validated diagnostic system; confirm important crop-health decisions with a qualified local agricultural expert.")
