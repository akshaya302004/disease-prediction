import pickle
import json
import sys
import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(SCRIPT_DIR, 'svc.pkl'), 'rb') as f:
    svc = pickle.load(f)

with open(os.path.join(SCRIPT_DIR, 'symptoms_dict.json'), 'r') as f:
    symptoms_dict = json.load(f)

with open(os.path.join(SCRIPT_DIR, 'diseases_list.json'), 'r') as f:
    diseases_list = json.load(f)

# Load recommendation datasets
description = pd.read_csv(os.path.join(SCRIPT_DIR, 'description.csv'))
precautions = pd.read_csv(os.path.join(SCRIPT_DIR, 'precautions_df.csv'))
workout = pd.read_csv(os.path.join(SCRIPT_DIR, 'workout_df.csv'))
medications = pd.read_csv(os.path.join(SCRIPT_DIR, 'medications.csv'))
diets = pd.read_csv(os.path.join(SCRIPT_DIR, 'diets.csv'))

def helper(dis):
    desc = description[description['Disease'] == dis]['Description']
    desc = " ".join([w for w in desc]) if not desc.empty else "No description available"

    pre = precautions[precautions['Disease'] == dis][['Precaution_1', 'Precaution_2', 'Precaution_3', 'Precaution_4']]
    pre = [col for col in pre.values[0]] if not pre.empty else ["No precautions available"]

    med = medications[medications['Disease'] == dis]['Medication']
    med = [m.strip("[]'").split("', '") if isinstance(m, str) and m.startswith('[') else m for m in med.values]
    med = med[0] if med and isinstance(med[0], list) else ["No medications available"]

    die = diets[diets['Disease'] == dis]['Diet']
    die = [d.strip("[]'").split("', '") if isinstance(d, str) and d.startswith('[') else d for d in die.values]
    die = die[0] if die and isinstance(die[0], list) else ["No diets available"]

    wrkout = workout[workout['disease'] == dis]['workout']
    wrkout = list(wrkout.values) if not wrkout.empty else ["No workouts available"]

    return desc, pre, med, die, wrkout

def predict_disease(symptoms):
    input_vector = np.zeros(len(symptoms_dict))
    valid_symptoms = []
    unrecognized = []
    
    # Validate each symptom
    for symptom in symptoms:
        if symptom in symptoms_dict:
            valid_symptoms.append(symptom)
            input_vector[symptoms_dict[symptom]] = 1
        else:
            unrecognized.append(symptom)
    
    # Check if there are any valid symptoms
    if not valid_symptoms:
        print(f"Warning: No valid symptoms found. Unrecognized symptoms: {unrecognized}", file=sys.stderr)
        return {"error": "Please enter proper word"}
    
    if unrecognized:
        print(f"Warning: Unrecognized symptoms: {unrecognized}", file=sys.stderr)
    
    # Proceed with prediction if there are valid symptoms
    pred_index = svc.predict([input_vector])[0]
    disease = diseases_list[str(pred_index)]
    desc, pre, med, die, wrkout = helper(disease)
    return {
        'disease': disease,
        'description': desc,
        'precautions': pre,
        'medications': med,
        'diets': die,
        'workouts': wrkout
    }

if __name__ == '__main__':
    print("Full sys.argv:", sys.argv, file=sys.stderr)
    raw_input = ''
    if len(sys.argv) > 1:
        try:
            raw_input = sys.argv[1].strip('"').strip("'")
            input_data = json.loads(raw_input)
        except json.JSONDecodeError:
            raw_input = ' '.join(sys.argv[1:]).strip('"').strip("'")
            input_data = json.loads(raw_input)
    else:
        print("No argument provided", file=sys.stderr)
        sys.exit(1)

    print("Parsed input:", raw_input, file=sys.stderr)
    symptoms = input_data['symptoms'] if isinstance(input_data['symptoms'], list) else [input_data['symptoms']]
    result = predict_disease(symptoms)
    print(json.dumps(result))