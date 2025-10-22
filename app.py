import sqlite3
import re
import pandas as pd
import matplotlib.pyplot as plt
import speech_recognition as sr
import pyttsx3

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.clock import mainthread



conn = sqlite3.connect("company.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS Employee(
    id INTEGER PRIMARY KEY,
    name TEXT,
    department TEXT,
    managerId INTEGER
)
""")
conn.commit()

cursor.execute("SELECT COUNT(*) FROM Employee")
if cursor.fetchone()[0] == 0:
    employees = [
        (101, "harini", "A", None),
        (102, "Dan", "A", 101),
        (103, "mano", "A", 101),
        (104, "Amy", "A", 101),
        (105, "arun", "A", 101),
        (106, "Raj", "B", 101),
        (107, "Renu", "B", 101),
        (108, "Ram", "B", 101),
        (109, "Rajesh", "C", 101),
        (110, "kani", "C", 101),
        (111, "lisha", "C", 101),
    ]
    cursor.executemany("INSERT INTO Employee VALUES (?, ?, ?, ?)", employees)
    conn.commit()


class VoiceSQLApp(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', padding=10, spacing=10, **kwargs)

        self.result_label = Label(text="🎤 Tap 'Speak' to ask your query", size_hint_y=None, height=50)
        self.add_widget(self.result_label)

        self.scroll = ScrollView(size_hint=(1, 0.7))
        self.output = Label(text="", size_hint_y=None)
        self.output.bind(texture_size=self.output.setter('size'))
        self.scroll.add_widget(self.output)
        self.add_widget(self.scroll)

        self.speak_btn = Button(text="🎤 Speak", size_hint_y=None, height=60)
        self.speak_btn.bind(on_press=self.process_speech)
        self.add_widget(self.speak_btn)

        self.query_input = TextInput(hint_text="Or type your query (e.g., department B)", size_hint_y=None, height=50)
        self.add_widget(self.query_input)

        self.submit_btn = Button(text="Run Query", size_hint_y=None, height=60)
        self.submit_btn.bind(on_press=self.run_query)
        self.add_widget(self.submit_btn)

        self.engine = pyttsx3.init()
        voices = self.engine.getProperty('voices')
        for voice in voices:
            if "Zira" in voice.name:
                self.engine.setProperty('voice', voice.id)
                break

    @mainthread
    def update_output(self, text):
        self.output.text = text

    def speak_text(self, text):
        self.engine.say(text)
        self.engine.runAndWait()

    def process_speech(self, instance):
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            self.update_output("🎙 Listening...")
            audio = recognizer.listen(source)
        try:
            user_text = recognizer.recognize_google(audio)
            self.update_output(f"📝 You said: {user_text}")
            self.execute_query(user_text)
        except Exception as e:
            self.update_output(f"❌ Could not recognize speech: {e}")

    def run_query(self, instance):
        user_text = self.query_input.text
        self.execute_query(user_text)

    def execute_query(self, user_text):
        conn = sqlite3.connect("company.db")
        cursor = conn.cursor()

        sql_query = "SELECT name FROM Employee ORDER BY name;"
        dept = None

        match = re.search(r"department\s+(A|B|C|see)", user_text, re.IGNORECASE)
        if match:
            dept_map = {'a': 'A', 'b': 'B', 'c': 'C', 'see': 'C'}
            dept = dept_map.get(match.group(1).lower(), match.group(1).upper())
            sql_query = f"SELECT name FROM Employee WHERE UPPER(TRIM(department)) = '{dept}' ORDER BY name;"

        cursor.execute(sql_query)
        results = [r[0] for r in cursor.fetchall()]
        conn.close()

        if results:
            names = ", ".join(results)
            self.update_output(f"✅ Found {len(results)} employees in department {dept}:\n{names}")
            self.speak_text(f"I found {len(results)} employees in department {dept}.")
        else:
            msg = f"No results found for department {dept}." if dept else "No employees found."
            self.update_output(msg)
            self.speak_text(msg)


class VoiceSQLAppMain(App):
    def build(self):
        return VoiceSQLApp()


if __name__ == '__main__':
    VoiceSQLAppMain().run()
