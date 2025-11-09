# music.py
from flask import (
    Blueprint, render_template, request, session, redirect, url_for, flash, current_app, send_file
)
from pydub import AudioSegment # Use pydub
from datetime import datetime
import os
from bson.objectid import ObjectId
from utils import get_all_possible_chords # Still need chords

music_bp = Blueprint('music', __name__)

# --- Updated Audio Concatenation Logic (removed bpm) ---
def generate_audio_from_chord_files(chord_progression):
    """
    Stitches pre-recorded chord audio files together.
    Assumes WAV files named like 'C.wav', 'Cm.wav' exist in instance/chord_audio.
    """
    base_path = os.path.join(current_app.instance_path, 'chord_audio')
    combined_audio = AudioSegment.empty()
    # Fixed duration for each chord (e.g., 2000ms = 2 seconds)
    # You might need to adjust this based on your actual audio file lengths
    chord_duration_ms = 2000

    print(f"Looking for chord files in: {base_path}")

    for chord_name in (chord_progression * 4): # Repeat progression
        filename = f"{chord_name}.wav" # Assuming WAV format
        filepath = os.path.join(base_path, filename)
        print(f"Attempting to load: {filepath}")

        if os.path.exists(filepath):
            try:
                chord_audio = AudioSegment.from_wav(filepath)
                # Trim or pad audio to the fixed duration
                if len(chord_audio) > chord_duration_ms:
                    chord_audio = chord_audio[:chord_duration_ms]
                elif len(chord_audio) < chord_duration_ms:
                    silence_needed = chord_duration_ms - len(chord_audio)
                    chord_audio += AudioSegment.silent(duration=silence_needed)
                
                combined_audio += chord_audio
            except Exception as e:
                print(f"Error loading or processing {filepath}: {e}")
                combined_audio += AudioSegment.silent(duration=chord_duration_ms)
        else:
            print(f"File not found: {filepath}")
            combined_audio += AudioSegment.silent(duration=chord_duration_ms)

    return combined_audio


# --- Routes ---
@music_bp.route('/generate', methods=['GET', 'POST'])
def generate():
    if 'user_id' not in session: flash('Please log in.', 'warning'); return redirect(url_for('auth.login'))
    mongo = current_app.mongo
    ragas = []
    try: # Fetch ragas robustly
        for doc in mongo.db.mappings.find({}, {"raga.name": 1, "_id": 0}):
            raga_info_raw = doc.get('raga'); raga_name=None
            if isinstance(raga_info_raw, list) and raga_info_raw: raga_name = raga_info_raw[0].get('name')
            elif isinstance(raga_info_raw, dict): raga_name = raga_info_raw.get('name')
            if raga_name: ragas.append(raga_name)
        ragas = sorted(list(set(ragas)))
    except Exception as e: flash(f"Error fetching ragas: {e}", "danger")

    preselected_raga = request.args.get('raga', None)

    if request.method == 'POST':
        raga_name=request.form.get('raga')
        # Removed duration and bpm reading from form

        raga_data=mongo.db.mappings.find_one({"raga.name":raga_name}) or mongo.db.mappings.find_one({"raga":{"$elemMatch":{"name":raga_name}}})
        if not raga_data: flash(f"No data for Raga: {raga_name}","danger"); return redirect(url_for('music.generate'))
        raga_info_raw=raga_data.get('raga'); raga_info={}
        if isinstance(raga_info_raw, list) and raga_info_raw: raga_info=next((i for i in raga_info_raw if i.get('name')==raga_name),{})
        elif isinstance(raga_info_raw, dict) and raga_info_raw.get('name')==raga_name: raga_info=raga_info_raw
        western_notes=raga_info.get('western_notes',[]); all_chords=get_all_possible_chords(western_notes)
        if not all_chords: flash(f"No chords for Raga: {raga_name}","danger"); return redirect(url_for('music.generate'))
        progression = (all_chords * 4)[:4] if len(all_chords)<4 else [all_chords[i%len(all_chords)] for i in [0,4,5,3]]

        # Generate audio using pydub (without bpm)
        try:
            final_audio = generate_audio_from_chord_files(progression) # Removed bpm argument
        except Exception as e:
             flash(f"Error during audio generation: {e}", "danger")
             print(f"Audio Generation Error: {e}")
             return redirect(url_for('music.generate'))

        if not final_audio or len(final_audio) == 0:
            flash("Generated audio was empty. Check if chord audio files exist.", "warning")
            return redirect(url_for('music.generate'))

        user_id=ObjectId(session['user_id'])
        output_format = "wav"
        filename = f"{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.{output_format}"
        compositions_dir=os.path.join(current_app.instance_path,'compositions'); os.makedirs(compositions_dir,exist_ok=True)
        filepath=os.path.join(compositions_dir, filename)

        try:
            print(f"Exporting combined audio to: {filepath}")
            final_audio.export(filepath, format=output_format)
        except Exception as e:
             flash(f"Error exporting audio file: {e}", "danger")
             print(f"Audio Export Error: {e}")
             return redirect(url_for('music.generate'))

        # Store composition data (tempo/duration are now fixed/calculated)
        calculated_duration = len(final_audio) // 1000 # Duration in seconds
        fixed_tempo = 90 # Or whatever default makes sense for your fixed audio files
        composition_data={"user_id":user_id,"raga":raga_name,"duration":calculated_duration,"tempo":fixed_tempo,"instrument":"Audio File","filename":filename,"timestamp":datetime.utcnow()}
        mongo.db.compositions.insert_one(composition_data)
        flash(f'Generated audio composition for {raga_name}!','success')
        return redirect(url_for('music.list_compositions'))

    # Pass ragas and preselected raga to the template
    return render_template('generate_music.html', title="Music Generation", ragas=ragas, preselected_raga=preselected_raga)


@music_bp.route('/compositions')
def list_compositions():
    if 'user_id' not in session: flash('Please log in.', 'warning'); return redirect(url_for('auth.login'))
    mongo = current_app.mongo; user_id = ObjectId(session['user_id'])
    compositions = list(mongo.db.compositions.find({"user_id": user_id}).sort("timestamp", -1))
    return render_template('compositions.html', title="My Compositions", compositions=compositions)


@music_bp.route('/play/<filename>')
def play(filename):
    if 'user_id' not in session: return "Unauthorized", 401
    compositions_dir=os.path.join(current_app.instance_path,'compositions'); filepath=os.path.join(compositions_dir,filename)
    if os.path.exists(filepath):
        mongo=current_app.mongo; user_id=ObjectId(session['user_id'])
        comp=mongo.db.compositions.find_one({"filename":filename,"user_id":user_id})
        if comp:
            mimetype = 'audio/wav' if filename.lower().endswith('.wav') else 'audio/mpeg' # Assuming WAV/MP3
            return send_file(filepath, mimetype=mimetype)
        else: return "Forbidden", 403
    return "File not found", 404

@music_bp.route('/download/<filename>')
def download(filename):
     if 'user_id' not in session: return "Unauthorized", 401
     compositions_dir=os.path.join(current_app.instance_path,'compositions'); filepath=os.path.join(compositions_dir,filename)
     if os.path.exists(filepath):
        mongo=current_app.mongo; user_id=ObjectId(session['user_id'])
        comp=mongo.db.compositions.find_one({"filename":filename,"user_id":user_id})
        if comp: return send_file(filepath, as_attachment=True)
        else: return "Forbidden", 403
     return "File not found", 404

@music_bp.route('/delete/<composition_id>', methods=['POST'])
def delete_composition(composition_id):
    if 'user_id' not in session: flash('Please log in.', 'warning'); return redirect(url_for('auth.login'))
    mongo=current_app.mongo; user_id=ObjectId(session['user_id']); comp_object_id=ObjectId(composition_id)
    composition=mongo.db.compositions.find_one({"_id":comp_object_id,"user_id":user_id})
    if not composition: flash('Not found or no permission.','danger'); return redirect(url_for('music.list_compositions'))
    filename=composition.get('filename')
    if filename:
        compositions_dir=os.path.join(current_app.instance_path,'compositions'); filepath=os.path.join(compositions_dir,filename)
        try:
            if os.path.exists(filepath): os.remove(filepath); print(f"Deleted file: {filepath}")
        except Exception as e: flash(f'Error deleting file: {e}','danger')
    result=mongo.db.compositions.delete_one({"_id":comp_object_id,"user_id":user_id})
    if result.deleted_count==1: flash('Composition deleted.','success')
    else: flash('Error deleting record.','danger')
    return redirect(url_for('music.list_compositions'))