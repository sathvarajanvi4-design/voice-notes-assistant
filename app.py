import io
import streamlit as st
import speech_recognition as sr
from gtts import gTTS
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

st.title("Voice Notes Assistant")

with open("notes.txt") as f:
    notes = [line.strip() for line in f if line.strip()]

vectorizer = TfidfVectorizer(stop_words="english")
note_numbers = vectorizer.fit_transform(notes)

recording = st.audio_input("Record your question")

if recording:
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(recording) as source:
            audio = recognizer.record(source)
        question = recognizer.recognize_google(audio, language="en-IN")
        st.write("You asked:", question)

        scores = cosine_similarity(vectorizer.transform([question]), note_numbers)[0]
        best = scores.argmax()
        answer = notes[best] if scores[best] > 0 else "I could not find this in your notes."
        st.success(answer)

        speech = io.BytesIO()
        gTTS(answer).write_to_fp(speech)
        st.audio(speech.getvalue(), format="audio/mp3", autoplay=True)
    except sr.UnknownValueError:
        st.warning("I could not understand. Please record again.")
    except sr.RequestError:
        st.error("Speech service is not reachable. Try again later.")
