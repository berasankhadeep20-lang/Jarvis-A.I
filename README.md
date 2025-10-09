JARVIS: A Voice-Controlled AI Assistant
JARVIS is a desktop AI assistant with a Graphical User Interface (GUI) built using Python. It's designed to perform a variety of tasks based on voice or text commands, streamlining your daily digital activities. This assistant is modular, making it easy to extend and add new functionalities.

✨ Features
JARVIS comes packed with several useful features:

🌐 Web Surfing: Opens websites and performs searches on popular platforms like Google, YouTube, Wikipedia, Amazon, and more. It can also compose pre-filled emails in Gmail or messages in WhatsApp.

📂 File Management: Organizes files in a specified directory either by their file type (e.g., moving all .pdf files into a "pdf" folder) or by a user-defined keyword.

📖 File Reader: Extracts and displays text content from various document formats, including:

PDF (.pdf)

Word Documents (.docx)

PowerPoint Presentations (.pptx)

Excel Spreadsheets (.xlsx)

🗓️ Google Calendar Integration: Schedules events directly in your Google Calendar. It handles authentication securely using the Google Calendar API.

🌍 Date & Time: Fetches and displays the current date and time for any country in the world.

🗣️ Voice and Text Interaction: Accepts commands through both voice recognition and text input via the GUI, providing a flexible user experience.

🖥️ Graphical User Interface: A clean and simple GUI built with Tkinter that displays the conversation history and provides an input field for text commands.

🔧 Setup and Installation
Follow these steps to get JARVIS running on your local machine.

1. Prerequisites
Python 3.7+

pip (Python package installer)

A working microphone for voice commands.

2. Clone the Repository
Clone this repository to your local machine using the following command:

Bash

git clone https://github.com/berasankhadeep20-lang/JARVIS-AI-Assistant.git
cd JARVIS-AI-Assistant
3. Install Required Libraries
Install all the necessary Python packages using the requirements.txt file.

Bash

pip install -r requirements.txt
The required libraries are:

pyttsx3

SpeechRecognition

PyAudio (may require separate installation steps depending on your OS)

PyPDF2

python-pptx

openpyxl

python-docx

pytz

google-api-python-client

google-auth-httplib2

google-auth-oauthlib

4. Set Up Google Calendar API
To enable the Google Calendar functionality, you need to set up credentials.

Enable the API: Go to the Google Cloud Console and create a new project.

Search for and enable the Google Calendar API for your project.

Create Credentials:

Go to the "Credentials" page.

Click on "Create Credentials" -> "OAuth client ID".

Select "Desktop app" as the application type.

Give it a name and click "Create".

Download JSON: Download the credentials.json file and place it in the root directory of the project.

When you run the Google Calendar feature for the first time, you will be prompted to authorize the application through your web browser. A token.json file will be created automatically to store your authorization tokens for future use.

🚀 How to Run
To start the assistant, run the main script from your terminal:

Bash

python main.py
A GUI window will appear, and JARVIS will greet you.

💬 Usage
After launching, the assistant will ask for a command.

You can speak one of the primary commands into your microphone:

"open website": To start the web surfing module.

"manage files": To organize files on your computer.

"read file": To extract text from a document.

"give date time": To get the time in a specific country.

"google calendar": To schedule an event.

"exit": To close the application.

Follow the subsequent voice or text prompts. For tasks requiring specific input like file paths or search queries, you'll need to type your response into the entry box at the bottom of the GUI and press Enter.

📁 Project Structure
The project is organized into several modules, each responsible for a specific functionality:

JARVIS-AI-Assistant/
│
├── main.py                 # Main script to run the assistant
├── GUI.py                  # Handles the Tkinter GUI
├── SpeechVoiceRecog.py     # Manages text-to-speech and speech recognition
├── WebSurfing.py           # Logic for opening and searching websites
├── FileManagement.py       # Functions for organizing files
├── FileReader.py           # Code for reading different file types
├── GoogleCalendar.py       # Integration with Google Calendar API
├── DateTime.py             # Fetches date and time for different timezones
├── credentials.json        # (You must add this) Google API credentials
├── token.json              # (Generated automatically) Stores user auth tokens
└── requirements.txt        # List of Python dependencies
🤝 Contributing
Contributions are welcome! If you have ideas for new features, improvements, or bug fixes, feel free to:

Fork the repository.

Create a new branch (git checkout -b feature/NewFeature).

Make your changes.

Commit your changes (git commit -m 'Add some NewFeature').

Push to the branch (git push origin feature/NewFeature).

Open a Pull Request.

📜 License
This project is licensed under the MIT License. See the LICENSE file for more details.
