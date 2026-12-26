import io
import streamlit as st
import speech_recognition as sr
from gtts import gTTS
from google import genai

st.title("Multilingual Voice Assistant")
st.caption("Answers can be wrong. Don't share private information.")

LANGUAGES = {
    "English": ("en-IN", "en"),
    "हिन्दी": ("hi-IN", "hi"),
    "ગુજરાતી": ("gu-IN", "gu"),
}
choice = st.selectbox("Language", list(LANGUAGES))
speech_code, voice_code = LANGUAGES[choice]

recording = st.audio_input("Record your question")

if recording:
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(recording) as source:
            audio = recognizer.record(source)
        question = recognizer.recognize_google(audio, language=speech_code)
        st.write("You asked:", question)

        client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        reply = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=f"Answer in simple {choice}, in 3 short sentences, plain text only: {question}",
        )
        st.success(reply.output_text)

        speech = io.BytesIO()
        gTTS(reply.output_text, lang=voice_code).write_to_fp(speech)
        st.audio(speech.getvalue(), format="audio/mp3", autoplay=True)
    except sr.UnknownValueError:
        st.warning("I could not understand. Please record again.")
    except Exception:
        st.error("Something went wrong or the free limit is used up. Try again later.")
