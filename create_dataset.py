import os
import pickle
import mediapipe as mp
import cv2
import argparse
from tqdm import tqdm # Import tqdm

from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core import base_options
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarkerOptions
from mediapipe.tasks.python.vision.core import vision_task_running_mode

# Argument parsing
parser = argparse.ArgumentParser(description='Create dataset from collected images.')
parser.add_argument('--data_dir', type=str, default='./data',
                    help='Directory containing the collected image data.')
parser.add_argument('--output_file', type=str, default='data.pickle',
                    help='Name of the output pickle file.')
args = parser.parse_args()

DATA_DIR = args.data_dir
OUTPUT_FILE = args.output_file

# Check if DATA_DIR exists
if not os.path.exists(DATA_DIR):
    print(f"Error: Data directory '{DATA_DIR}' not found. Please run collect_img.py first.")
    exit()

# Create a hand landmarker instance
base_options = base_options.BaseOptions(model_asset_path='hand_landmarker.task')
options = HandLandmarkerOptions(base_options=base_options, running_mode=vision_task_running_mode.VisionTaskRunningMode.IMAGE, num_hands=1)
landmarker = vision.HandLandmarker.create_from_options(options)


data = []
labels = []
for dir_ in tqdm(os.listdir(DATA_DIR), desc="Processing classes"):
    class_path = os.path.join(DATA_DIR, dir_)
    if not os.path.isdir(class_path):
        continue # Skip if it's not a directory

    for img_path in tqdm(os.listdir(class_path), desc=f"Processing images in {dir_}"):
        data_aux = []

        img_full_path = os.path.join(class_path, img_path)
        img = cv2.imread(img_full_path)
        if img is None:
            print(f"Warning: Could not read image {img_full_path}, skipping...")
            continue
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        results = landmarker.detect(mp_image)

        if not results.hand_landmarks:
            # print(f"No hand detected in {img_full_path}, skipping...") # Too verbose with tqdm
            continue

        for hand_landmarks in results.hand_landmarks: # Access hand_landmarks from the result object
            if len(hand_landmarks) != 21: # Explicitly check for 21 landmarks
                print(f"Incomplete landmarks ({len(hand_landmarks)}) in {img_full_path}, skipping...")
                continue

            x_ = []
            y_ = []
            for i in range(len(hand_landmarks)):
                x = hand_landmarks[i].x
                y = hand_landmarks[i].y
                x_.append(x)
                y_.append(y)

            for i in range(len(hand_landmarks)):
                x = hand_landmarks[i].x
                y = hand_landmarks[i].y
                data_aux.append(x - min(x_))
                data_aux.append(y - min(y_))

        # We expect 42 values (21 landmarks * 2 coordinates)
        if len(data_aux) == 42:
            data.append(data_aux)
            labels.append(dir_)
        # else: # Too verbose with tqdm
            # print(f"Incomplete normalized data in {img_full_path}, skipping...")

# Save the dataset
with open(OUTPUT_FILE, 'wb') as f:
    pickle.dump({'data': data, 'labels': labels}, f)

print(f"Dataset saved successfully to {OUTPUT_FILE}! Total samples: {len(data)}")