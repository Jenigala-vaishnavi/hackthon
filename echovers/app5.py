import streamlit as st
from gtts import gTTS

st.title("EchoVerse - AI Audiobook Creator")

# Upload or paste text
uploaded_file = st.file_uploader("Upload a .txt file", type="txt")
text_input = st.text_area("Or paste your text here")

text = ""
if uploaded_file:
    text = uploaded_file.read().decode("utf-8")
elif text_input:
    text = text_input

# Tone selection
tone = st.selectbox("Choose tone:", ["Neutral", "Suspenseful", "Inspiring"])

# Rewrite Text button
if st.button("Rewrite Text"):
    rewritten_text = f"[{tone} version of]: {text}"
    st.subheader("Rewritten Text")
    st.write(rewritten_text)
    st.session_state['rewritten_text'] = rewritten_text  # Save text for audio

# Generate Audio button (separate)
if 'rewritten_text' in st.session_state and st.button("Generate Audio"):
    audio_file = "output.mp3"
    gTTS(text=st.session_state['rewritten_text'], lang="en").save(audio_file)
    st.audio(audio_file)
    st.download_button("Download MP3", open(audio_file, "rb"), file_name="audiobook.mp3")
