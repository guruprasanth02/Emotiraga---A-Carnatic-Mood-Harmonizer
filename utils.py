# utils.py
import re
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import nltk
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

# --- NLP & Music Logic ---
analyzer = SentimentIntensityAnalyzer()
lemmatizer = WordNetLemmatizer()

def detect_emotion_from_text(text, db):
    """
    Detects emotion by lemmatizing input words and matching them against aliases from the DB.
    Uses VADER sentiment as a fallback.
    """
    all_mappings = list(db.mappings.find({}))
    input_words = word_tokenize(text.lower())
    
    lemmatized_words = []
    for word in input_words:
        lemmatized_words.append(lemmatizer.lemmatize(word, pos='n')) # Noun
        lemmatized_words.append(lemmatizer.lemmatize(word, pos='v')) # Verb
        lemmatized_words.append(lemmatizer.lemmatize(word, pos='a')) # Adjective

    words_to_check = set(input_words + lemmatized_words)

    for mapping in all_mappings:
        keywords = {mapping['emotion'].lower()} | {alias.lower() for alias in mapping.get('aliases', [])}
        if not words_to_check.isdisjoint(keywords):
            return mapping['emotion']

    vs = analyzer.polarity_scores(text)
    if vs['compound'] >= 0.5: return 'joy'
    if vs['compound'] <= -0.5: return 'sadness'
    if -0.1 < vs['compound'] < 0.1: return 'peace'
        
    return None

def get_all_possible_chords(scale_notes):
    """
    Generates all possible major and minor triads using chord-scale compatibility,
    relying on numerical semitone values for accuracy.
    """
    possible_chords = []
    
    # Map ALL notes (input and internal) to a canonical sharp/flat form
    canonical_map = {
        'C': 'C', 'B#': 'C',
        'C#': 'Db', 'Db': 'Db', 'D♭': 'Db',
        'D': 'D',
        'D#': 'Eb', 'Eb': 'Eb', 'E♭': 'Eb',
        'E': 'E', 'Fb': 'E', 'F♭': 'E',
        'F': 'F', 'E#': 'F',
        'F#': 'Gb', 'Gb': 'Gb', 'G♭': 'Gb',
        'G': 'G',
        'G#': 'Ab', 'Ab': 'Ab', 'A♭': 'Ab',
        'A': 'A',
        'A#': 'Bb', 'Bb': 'Bb', 'B♭': 'Bb',
        'B': 'B', 'Cb': 'B', 'C♭': 'B'
    }
    
    # Map semitone values BACK to canonical note names (prefer flats for common keys)
    semitone_map = {
        0: 'C', 1: 'Db', 2: 'D', 3: 'Eb', 4: 'E', 5: 'F',
        6: 'Gb', 7: 'G', 8: 'Ab', 9: 'A', 10: 'Bb', 11: 'B'
    }
    
    # Map canonical names to semitone values
    chromatic_map_canonical = {v: k for k, v in semitone_map.items()}

    # 1. Convert input scale_notes to canonical semitone values and create a set
    scale_semitones = set()
    canonical_note_names_in_scale = [] # Keep track of original canonical names for chord naming
    for note in scale_notes:
        canon_name = canonical_map.get(note)
        if canon_name and canon_name in chromatic_map_canonical:
            semitone = chromatic_map_canonical[canon_name]
            scale_semitones.add(semitone)
            if canon_name not in canonical_note_names_in_scale:
                 canonical_note_names_in_scale.append(canon_name)
        else:
            print(f"Warning: Skipping unrecognized note '{note}' in input scale.")
            
    if len(scale_semitones) < 3: return []

    # 2. Iterate through unique canonical scale notes as roots
    for root_note_canonical in canonical_note_names_in_scale:
        if root_note_canonical not in chromatic_map_canonical: continue 
            
        root_val = chromatic_map_canonical[root_note_canonical]

        # 3. Calculate theoretical Major chord semitones
        major_third_val = (root_val + 4) % 12
        perfect_fifth_val = (root_val + 7) % 12
        major_chord_semitones = {root_val, major_third_val, perfect_fifth_val}

        # 4. Check if Major chord semitones are a subset of the scale semitones
        if major_chord_semitones.issubset(scale_semitones):
            possible_chords.append(f"{root_note_canonical}") # Use canonical root name

        # 5. Calculate theoretical minor chord semitones
        minor_third_val = (root_val + 3) % 12
        minor_chord_semitones = {root_val, minor_third_val, perfect_fifth_val}

        # 6. Check if minor chord semitones are a subset of the scale semitones
        if minor_chord_semitones.issubset(scale_semitones):
            possible_chords.append(f"{root_note_canonical}m") # Use canonical root name + 'm'
            
    return sorted(list(set(possible_chords)))