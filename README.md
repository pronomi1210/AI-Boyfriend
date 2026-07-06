# 💙 AI Boyfriend Chatbot

An AI-powered virtual boyfriend built using **Python, NLP, and LLM APIs**, capable of engaging in meaningful, emotional, and context-aware conversations.

---

## 🚀 Features

- Real-time chat interface using Streamlit  
- Context-aware conversations (session memory)  
- Emotion-aware responses using NLP  
- Fast responses powered by Groq API  
- No database required (lightweight design)

---

## 🛠 Tech Stack

- Python  
- Streamlit  
- Groq API (LLM)  
- OpenAI-compatible SDK  
- TextBlob (NLP / sentiment analysis)  
- python-dotenv  

---

## 📁 Project Structure

ai-boyfriend/
│
├── app.py              # Main Streamlit app  
├── prompts.py          # System prompt (personality)  
├── utils.py            # NLP functions (mood detection)  
├── requirements.txt    # Dependencies  
├── .gitignore  
└── README.md  

---

## ⚙️ Setup Instructions

### 1. Clone the repository

git clone https://github.com/YOUR_USERNAME/ai-boyfriend.git  
cd ai-boyfriend  

---

### 2. Create virtual environment

python3 -m venv .venv  
source .venv/bin/activate  

---

### 3. Install dependencies

pip install -r requirements.txt  

---

### 4. Add API Key 

Create a `.env` file:

touch .env  

Add your Groq API key:

GROQ_API_KEY=your_api_key_here  

---

### 5. Run the app

streamlit run app.py  

---

## 💬 How it Works

1. User enters a message in the Streamlit UI  
2. NLP detects the user’s mood  
3. System prompt + mood + chat history is sent to the LLM  
4. AI generates a response  
5. Response is displayed in real-time  

---

## 🔐 Security Note

- API keys are stored in `.env` (not pushed to GitHub)  
- `.gitignore` prevents sensitive data leaks  

---

## 📸 Future Improvements

- Voice interaction  
- Long-term memory (database integration)  
- Personalized personality modes  
- Mobile-friendly UI  

---

## 👩‍💻 Author

Chinmayee Parija  

---

## ⭐ Support

If you like this project, give it a star on GitHub!
# ai_bf
