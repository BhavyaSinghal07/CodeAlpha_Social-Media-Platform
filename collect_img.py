import os
import cv2
import mediapipe as mp
import argparse
import numpy as np

from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core import base_options
from mediapipe.tasks.python.vision import hand_landmarker
from mediapipe.tasks.python.vision.core import vision_task_running_mode
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarkerOptions

parser = argparse.ArgumentParser(description='Collect images for sign language dataset.')
parser.add_argument('--data_dir', type=str, default='./data',
                    help='Directory to store the collected images.')
parser.add_argument('--dataset_size', type=int, default=100,
                    help='Number of images to collect for each class.')
args = parser.parse_args()

DATA_DIR = args.data_dir
dataset_size = args.dataset_size

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

classes = [chr(i) for i in range(65, 91)] + ['SPACE']
number_of_classes = len(classes)

# Create a hand landmarker instance
base_options = base_options.BaseOptions(model_asset_path='hand_landmarker.task')
options = HandLandmarkerOptions(base_options=base_options, running_mode=vision_task_running_mode.VisionTaskRunningMode.IMAGE, num_hands=1)
landmarker = vision.HandLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)  # Change to 0 for your main webcam
if not cap.isOpened():
    print("Error: Could not open video stream.")
    exit()

for letter in classes:
    class_dir = os.path.join(DATA_DIR, letter)
    if not os.path.exists(class_dir):
        os.makedirs(class_dir)

    print(f'Collecting data for class {letter}')
    
    # Wait for user to be ready
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to grab frame.")
            break

        cv2.putText(frame, f'Ready to collect for "{letter}"? Press "Q" to start.', (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)
        cv2.putText(frame, 'Press "E" to exit all collection.', (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 1, cv2.LINE_AA)
        cv2.imshow('frame', frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        if key == ord('e'):
            cap.release()
            cv2.destroyAllWindows()
            exit()
    
    # Countdown before starting image capture
    for i in range(3, 0, -1):
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to grab frame during countdown.")
            break
        cv2.putText(frame, f'Starting in {i}...', (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.imshow('frame', frame)
        cv2.waitKey(1000) # Wait for 1 second

    counter = 0
    while counter < dataset_size:
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to grab frame during collection.")
            break

        # Detect hand
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        results = landmarker.detect(mp_image)

        # Only save if hand is detected
        if results.hand_landmarks:
            cv2.imwrite(os.path.join(class_dir, f'{counter}.jpg'), frame)
            counter += 1
            cv2.putText(frame, f'Class: {letter} - Captured: {counter}/{dataset_size}', (20, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

        # Drawn for visual feedback (commented out)
        # if results.hand_landmarks:
        #     for hand_landmarks in results.hand_landmarks:
        #         # Here you would need a drawing utility, which is not available in the new API in the same way.
        #         # You would have to manually iterate through the landmarks and draw them using cv2.
        #         pass
        
        cv2.putText(frame, 'Press "Q" to skip this class, "E" to exit all collection.', (20, 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 1, cv2.LINE_AA)

        cv2.imshow('frame', frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print(f"Skipping class {letter}.")
            break # Break out of inner loop to move to next class
        if key == ord('e'):
            cap.release()
            cv2.destroyAllWindows()
            exit()

cap.release()
cv2.destroyAllWindows()