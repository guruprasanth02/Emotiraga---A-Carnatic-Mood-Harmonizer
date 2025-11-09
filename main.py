# main.py
from flask import (
    Blueprint, render_template, request, jsonify, session, redirect, url_for, flash, current_app
)
from bson.objectid import ObjectId
from forms import EmotionForm
from utils import detect_emotion_from_text, get_all_possible_chords # Import from utils

main_bp = Blueprint('main', __name__)

# --- Routes ---
@main_bp.route('/')
def home():
    return render_template('home.html', title="Home")

@main_bp.route('/detect', methods=['GET'])
def detect_emotion_page():
    if 'user_id' not in session:
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('auth.login'))

    mongo = current_app.mongo
    user = mongo.db.users.find_one({'_id': ObjectId(session['user_id'])})
    if not user:
        session.clear()
        return redirect(url_for('auth.login'))

    form = EmotionForm()
    return render_template('detect.html', form=form, user=user, title="Detect Emotion")

@main_bp.route('/about')
def about():
    return render_template('about.html', title="About")

@main_bp.route('/explore')
def explore_ragas():
    # REMOVED Database query - data is now hardcoded in explore.html
    if 'user_id' not in session:
        flash('Please log in to explore the ragas.', 'warning')
        return redirect(url_for('auth.login'))
    # Just render the template, no data needed from backend
    return render_template('explore.html', title="Explore Ragas")


@main_bp.route('/generate-chords', methods=['POST'])
def generate_chords():
    if 'user_id' not in session:
        return jsonify({'error': 'Authentication required.'}), 401

    mongo = current_app.mongo
    data = request.get_json()
    emotion_input = data.get('emotion_input', '')

    if not emotion_input:
        return jsonify({'error': 'No emotion input provided.'}), 400

    # Check for placeholder inputs first
    if emotion_input == "audio_recorded":
        return jsonify({'error': 'Voice emotion detection is not yet implemented.'}), 400
    if emotion_input == "image_uploaded":
        return jsonify({'error': 'Face emotion detection is not yet implemented.'}), 400

    detected_emotion = detect_emotion_from_text(emotion_input, mongo.db)

    if not detected_emotion:
         # Check if it was a direct emoji/color input that IS in the DB
        direct_match = mongo.db.mappings.find_one({"emotion": emotion_input.lower()})
        if direct_match:
            detected_emotion = direct_match['emotion']
        else:
            return jsonify({'error': f"Could not determine a primary emotion from: '{emotion_input}'"}), 404


    raga_data = mongo.db.mappings.find_one({'emotion': detected_emotion})

    if not raga_data:
        return jsonify({'error': f"Could not find a raga for the emotion: '{detected_emotion}'"}), 404

    raga_info_raw = raga_data.get('raga')
    raga_info = {}
    if isinstance(raga_info_raw, list) and raga_info_raw:
        raga_info = raga_info_raw[0]
    elif isinstance(raga_info_raw, dict):
        raga_info = raga_info_raw

    western_notes = raga_info.get('western_notes', [])

    if not western_notes:
        return jsonify({'error': 'Raga data in the database is missing western notes.'}), 500

    all_possible_chords = get_all_possible_chords(western_notes)

    progression = []
    if len(all_possible_chords) >= 4:
        progression = [
            all_possible_chords[0],
            all_possible_chords[4 % len(all_possible_chords)],
            all_possible_chords[5 % len(all_possible_chords)],
            all_possible_chords[3 % len(all_possible_chords)]
        ]
    elif all_possible_chords:
        progression = (all_possible_chords * 4)[:4]

    return jsonify({
        "detected_emotion": detected_emotion,
        "raga": raga_info.get('name', 'Unknown'),
        "western_notes": list(dict.fromkeys(western_notes)),
        "all_chords": all_possible_chords,
        "progression": progression
    })