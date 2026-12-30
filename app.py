import io
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
import streamlit as st
import speech_recognition as sr
from gtts import gTTS
from google import genai


def get_weather(city):
    try:
        place = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1},
            timeout=10,
        ).json()["results"][0]
        weather = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,relative_humidity_2m,precipitation",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "timezone": "auto",
                "forecast_days": 1,
            },
            timeout=10,
        ).json()
        zone = ZoneInfo(weather["timezone"])
        local = datetime.now(zone).strftime("%A, %d %B %Y, %I:%M %p")
        return (f"Weather for {place['name']}, {place.get('country', '')}. "
                f"Local time there: {local}. "
                f"Now: {weather['current']}. Today: {weather['daily']}")
    except Exception:
        return "Live weather is not available right now."


st.title("Multilingual Voice Assistant")
st.caption("Weather is live. Other answers come from an AI model and may be out of date or wrong. "
           "Don't share private information.")

LANGUAGES = {
    "English": ("en-IN", "en"),
    "हिन्दी": ("hi-IN", "hi"),
    "ગુજરાતી": ("gu-IN", "gu"),
}
choice = st.selectbox("Language", list(LANGUAGES))
speech_code, voice_code = LANGUAGES[choice]
default_city = st.text_input("Your city (used if you don't say one)", "Surat")

recording = st.audio_input("Record your question")
typed = st.text_input("Or type your question and press Enter")

question = typed.strip()
if recording and not question:
    try:
        recognizer = sr.Recognizer()
        with sr.AudioFile(recording) as source:
            audio = recognizer.record(source)
        question = recognizer.recognize_google(audio, language=speech_code)
    except sr.UnknownValueError:
        st.warning("I could not understand. Please record again or type your question.")
    except Exception as e:
        st.error(f"Voice input failed ({type(e).__name__}). Please type your question.")

if question:
    st.write("You asked:", question)
    answer = ""
    try:
        client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

        # Step 1: find which place the question is about
        found = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input="If this question asks about weather in a named place, reply with only "
                  "the city name in English. Otherwise reply NONE. Question: " + question,
        ).output_text.strip()
        city = default_city if found.upper().startswith("NONE") else found

        # Step 2: get the weather and answer
        prompt = (
            f"Answer in simple {choice}, in 3 short sentences, plain text only.\n"
            f"{get_weather(city)}\n"
            "Use the weather data above only for weather questions, in Celsius, and name the place. "
            "For all other questions, answer from your general knowledge. "
            "If the answer can change over time, such as who holds a job or position, "
            "still answer, and say it is as of March 2026 and may have changed. "
            "For today's news, scores or prices, say you cannot check them live.\n"
            f"Question: {question}"
        )
        reply = client.interactions.create(model="gemini-3.5-flash-lite", input=prompt)
        answer = reply.output_text
        st.success(answer)
    except Exception as e:
        st.error(f"AI answer failed: {type(e).__name__}: {str(e)[:300]}")

    if answer:
        try:
            speech = io.BytesIO()
            gTTS(answer, lang=voice_code).write_to_fp(speech)
            st.audio(speech.getvalue(), format="audio/mp3", autoplay=True)
        except Exception:
            st.info("The voice reply is not available right now. Please read the answer above.")

st.caption("Weather data by Open-Meteo.com")
