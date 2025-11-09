from flask import Flask
from flask_pymongo import PyMongo
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
import os

# --- App Initialization ---
app = Flask(__name__, instance_relative_config=True)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'a_truly_secret_key_that_is_long_and_random')
app.config["MONGO_URI"] = os.environ.get("MONGO_URI", "mongodb://localhost:27017/emotiraga")

# Ensure the instance folder exists
try:
    os.makedirs(app.instance_path)
except OSError:
    pass

# --- Extensions Initialization ---
mongo = PyMongo(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

# Attach extensions to the app context for use in blueprints
app.mongo = mongo
app.bcrypt = bcrypt

# --- User Loader ---
@login_manager.user_loader
def load_user(user_id):
    # This function is required by Flask-Login but we handle users manually
    return None

# --- Blueprints Registration ---
from main import main_bp
from auth import auth_bp
from music import music_bp # Import the new music blueprint

app.register_blueprint(main_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(music_bp, url_prefix='/music') # Register the new blueprint

# --- Run Application ---
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)