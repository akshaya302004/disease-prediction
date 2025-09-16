import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score
import pickle
import os
import json

# Ensure ml_model directory exists
if not os.path.exists('ml_model'):
    os.makedirs('ml_model')

# Load dataset
dataset = pd.read_csv(r'C:\Users\apoor\OneDrive\Desktop\se\ml_model\Training.csv')

# Prepare features and target
X = dataset.drop('prognosis', axis=1)
y = dataset['prognosis']

# Encode target labels
le = LabelEncoder()
le.fit(y)
Y = le.transform(y)

# Create symptoms_dict and diseases_list
symptoms_dict = {col: idx for idx, col in enumerate(X.columns)}
diseases_list = {str(idx): disease for idx, disease in enumerate(le.classes_)}

# Save symptoms_dict and diseases_list
with open('ml_model/symptoms_dict.json', 'w') as f:
    json.dump(symptoms_dict, f)
with open('ml_model/diseases_list.json', 'w') as f:
    json.dump(diseases_list, f)

# Split data
X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.3, random_state=20)

# Train SVC model
svc = SVC(kernel='linear')
svc.fit(X_train, y_train)

# Evaluate model
ypred = svc.predict(X_test)
print("Accuracy:", accuracy_score(y_test, ypred))

# Save model to ml_model/svc.pkl
pickle.dump(svc, open('ml_model/svc.pkl', 'wb'))