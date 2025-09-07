import streamlit as st
import speech_recognition as sr
import sounddevice as sd
import wavio
import tempfile
import os

st.set_page_config(page_title="Marathi Speech-to-Text", page_icon="🗣️", layout="wide")
st.title("🗣️ Marathi Speech-to-Text Recorder")
st.markdown(
    """
    Speak in Marathi and get the text output.
    You can record up to **2 hours**. Use the slider below to select duration.
    """
)

# Sidebar for settings
st.sidebar.header("Settings")
duration = st.sidebar.slider("🎙️ Select recording duration (seconds)", 5, 7200, 30)
fs = 16000  # sample rate for Google API
channels = 1  # mono

# Buttons in columns
col1, col2 = st.columns(2)
with col1:
    start_btn = st.button("🎤 Start Recording")
with col2:
    stop_btn = st.button("🛑 Stop Recording")  # optional if you implement chunked version later

# Status placeholder
status_placeholder = st.empty()
text_placeholder = st.empty()

if start_btn:
    status_placeholder.info(f"🎙️ Recording started for {duration} seconds... Please speak clearly.")
    
    # Record audio
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=channels, dtype='int16')
    sd.wait()
    
    # Save to temp WAV
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
        temp_filename = temp_file.name
    wavio.write(temp_filename, audio, fs, sampwidth=2)
    
    status_placeholder.success("✅ Recording finished and saved!")

    # Convert speech to text
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(temp_filename) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data, language="mr-IN")
        text_placeholder.subheader("📝 Recognized Marathi Text:")
        text_placeholder.text_area("Transcription", text, height=250)
    except sr.UnknownValueError:
        status_placeholder.error("⚠️ Could not understand audio. Speak clearly.")
    except sr.RequestError as e:
        status_placeholder.error(f"⚠️ API request error: {e}")
    finally:
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
