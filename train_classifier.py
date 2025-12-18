import os
import pickle
import argparse

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import numpy as np

# Argument parsing
parser = argparse.ArgumentParser(description='Train a sign language classifier.')
parser.add_argument('--data_file', type=str, default='./data.pickle',
                    help='Path to the input data pickle file.')
parser.add_argument('--model_file', type=str, default='model.p',
                    help='Path to save the trained model pickle file.')
parser.add_argument('--n_estimators', type=int, default=100,
                    help='Number of trees in the random forest.')
parser.add_argument('--max_depth', type=int, default=None,
                    help='Maximum depth of the tree. None means unlimited.')
parser.add_argument('--random_state', type=int, default=42,
                    help='Random state for reproducibility.')
args = parser.parse_args()

DATA_FILE = args.data_file
MODEL_FILE = args.model_file
N_ESTIMATORS = args.n_estimators
MAX_DEPTH = args.max_depth
RANDOM_STATE = args.random_state

# Check if DATA_FILE exists
if not os.path.exists(DATA_FILE):
    print(f"Error: Data file '{DATA_FILE}' not found. Please run create_dataset.py first.")
    exit()

print(f"Loading data from {DATA_FILE}...")
with open(DATA_FILE, 'rb') as f:
    data_dict = pickle.load(f)

data = np.asarray(data_dict['data'])
labels = np.asarray(data_dict['labels'])

print(f"Splitting data into training and testing sets with test size 0.2 and random state {RANDOM_STATE}...")
x_train, x_test, y_train, y_test = train_test_split(data, labels, test_size=0.2, shuffle=True, stratify=labels, random_state=RANDOM_STATE)

print(f"Training RandomForestClassifier with n_estimators={N_ESTIMATORS}, max_depth={MAX_DEPTH}...")
model = RandomForestClassifier(n_estimators=N_ESTIMATORS, max_depth=MAX_DEPTH, random_state=RANDOM_STATE)

model.fit(x_train, y_train)

y_predict = model.predict(x_test)

score = accuracy_score(y_predict, y_test)

print(f'\n{score * 100:.2f}% of samples were classified correctly!')
print("\nClassification Report:")
print(classification_report(y_test, y_predict))

print(f"Saving trained model to {MODEL_FILE}...")
with open(MODEL_FILE, 'wb') as f:
    pickle.dump({'model': model}, f)

print("Training complete and model saved.")