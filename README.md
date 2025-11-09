# 🎵 Emotiraga - A Carnatic Mood Harmonizer 🎵

Welcome to **Emotiraga**, an innovative web application that bridges the world of emotions and Carnatic music! 🌟 This project analyzes your mood through text input and generates personalized Carnatic music compositions to harmonize and uplift your spirits. 🎶😊

## ✨ Features

- **Mood Detection**: Analyze your emotions using advanced sentiment analysis powered by NLTK and VADER. 📝🔍
- **Carnatic Music Generation**: Create unique musical compositions based on your detected mood, blending traditional Indian ragas with modern technology. 🎼🤖
- **User Authentication**: Secure login and registration system to personalize your musical journey. 🔐👤
- **Composition Library**: Save, explore, and playback your generated music pieces. 📚🎧
- **Interactive UI**: User-friendly web interface with intuitive navigation and responsive design. 💻🌐
- **Audio Playback**: Listen to chord progressions and full compositions directly in your browser. 🔊🎵

## 🚀 Installation

Follow these steps to set up Emotiraga on your local machine:

### Prerequisites
- Python 3.8 or higher 🐍
- MongoDB (local or cloud instance) 🍃
- Git (for cloning the repository) 📥

### Steps
1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-username/emotiraga.git
   cd emotiraga
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv raga
   raga\Scripts\activate  # On Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   - Create a `.env` file in the root directory
   - Add your MongoDB URI and secret key:
     ```
     MONGO_URI=mongodb://localhost:27017/emotiraga
     SECRET_KEY=your_super_secret_key_here
     ```

5. **Download NLTK data** (if not already done):
   ```bash
   python download_nltk.py
   ```

6. **Run the application**:
   ```bash
   python app.py
   ```

7. **Access the app**:
   Open your browser and navigate to `http://localhost:8000` 🌐

## 🎯 Usage

1. **Register/Login**: Create an account or log in to access personalized features. 📝
2. **Detect Mood**: Enter text describing your current feelings on the detect page. 💭
3. **Generate Music**: Based on your mood, let Emotiraga create a harmonious Carnatic composition. 🎼
4. **Explore Compositions**: Browse your saved music pieces and listen to them. 🎧
5. **Customize**: Experiment with different moods and generate new compositions. 🔄

## 🛠️ Technologies Used

- **Backend**: Flask 🐍
- **Database**: MongoDB 🍃
- **Authentication**: Flask-Login, Flask-Bcrypt 🔐
- **Sentiment Analysis**: NLTK, VADER Sentiment 📊
- **Audio Processing**: PyDub 🎵
- **Frontend**: HTML, CSS, JavaScript (via Jinja2 templates) 💻
- **Other**: Flask-WTF for forms, Flask-CORS for API access 🌐

## 🤝 Contributing

We welcome contributions to Emotiraga! 🎉 If you'd like to improve the project:

1. Fork the repository 🍴
2. Create a feature branch: `git checkout -b feature/amazing-feature` 🌿
3. Commit your changes: `git commit -m 'Add amazing feature'` 💾
4. Push to the branch: `git push origin feature/amazing-feature` 📤
5. Open a Pull Request 🚀

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details. 📜

---

Made with ❤️ for music lovers and emotion enthusiasts. Let your mood find its melody! 🎵😄
