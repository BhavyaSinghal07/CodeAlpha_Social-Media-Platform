import os
import pickle
import cv2
import mediapipe as mp
import numpy as np
import pyttsx3
import argparse
from collections import deque # For storing results from the callback

from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core import base_options
from mediapipe.tasks.python.vision.hand_landmarker import HandLandmarkerOptions, HandLandmarksConnections
from mediapipe.tasks.python.vision.core import vision_task_running_mode

# Argument parsing
parser = argparse.ArgumentParser(description='Real-time Sign Language Detector Inference.')
parser.add_argument('--model_file', type=str, default='./model.p',
                    help='Path to the trained model pickle file.')
parser.add_argument('--char_threshold', type=int, default=5,
                    help='Number of consecutive identical predictions to accumulate a character.')
args = parser.parse_args()

MODEL_FILE = args.model_file
CHAR_THRESHOLD = args.char_threshold

# Check if MODEL_FILE exists
if not os.path.exists(MODEL_FILE):
    print(f"Error: Model file '{MODEL_FILE}' not found. Please run train_classifier.py first.")
    exit()

model_dict = pickle.load(open(MODEL_FILE, 'rb'))
model = model_dict['model']

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open webcam")
    exit()

# Global variable to store the latest detection result
detection_result_queue = deque(maxlen=1)

def print_result(result: mp.tasks.vision.HandLandmarkerResult, output_image: mp.Image, timestamp_ms: int):
    detection_result_queue.append(result)

# Create a hand landmarker instance with the live stream mode
base_options = base_options.BaseOptions(model_asset_path='hand_landmarker.task')
options = HandLandmarkerOptions(
    base_options=base_options,
    running_mode=vision_task_running_mode.VisionTaskRunningMode.LIVE_STREAM,
    num_hands=1,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5,
    result_callback=print_result)
landmarker = vision.HandLandmarker.create_from_options(options)

labels_dict = {i: chr(65+i) for i in range(26)}
labels_dict[26] = ' ' 

engine = pyttsx3.init()

sentence = ""
previous_char = ""
char_count = 0 

# Function to draw landmarks
def draw_landmarks_on_image(rgb_image, detection_result: mp.tasks.vision.HandLandmarkerResult):
    annotated_image = np.copy(rgb_image)

    if detection_result.hand_landmarks:
        for hand_landmarks in detection_result.hand_landmarks:
            # Draw the landmarks (circles)
            for landmark_point in hand_landmarks:
                x_pixel = int(landmark_point.x * rgb_image.shape[1])
                y_pixel = int(landmark_point.y * rgb_image.shape[0])
                cv2.circle(annotated_image, (x_pixel, y_pixel), 5, (0, 255, 0), -1) # Green circles

            # Draw the connections (lines)
            for connection in HandLandmarksConnections.HAND_CONNECTIONS:
                start_node = hand_landmarks[connection.start]
                end_node = hand_landmarks[connection.end]
                start_x = int(start_node.x * rgb_image.shape[1])
                start_y = int(start_node.y * rgb_image.shape[0])
                end_x = int(end_node.x * rgb_image.shape[1])
                end_y = int(end_node.y * rgb_image.shape[0])
                cv2.line(annotated_image, (start_x, start_y), (end_x, end_y), (255, 0, 0), 2) # Blue lines
    return annotated_image

timestamp_ms = 0 # Initialize timestamp for live stream mode

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame")
        break

    frame = cv2.flip(frame, 1)
    H, W, _ = frame.shape
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Convert the frame to a MediaPipe Image and send to the landmarker
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
    landmarker.detect_async(mp_image, timestamp_ms)
    timestamp_ms += 1 # Increment timestamp

    current_detection_result = None
    if detection_result_queue:
        current_detection_result = detection_result_queue.popleft()

    # Draw landmarks if available
    if current_detection_result and current_detection_result.hand_landmarks:
        frame = draw_landmarks_on_image(frame_rgb, current_detection_result)
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR) # Convert back to BGR for cv2.imshow

        data_aux = []
        x_coords_in_frame = []
        y_coords_in_frame = []
        
        # Assuming only one hand for simplicity, take the first hand's landmarks
        hand_landmarks = current_detection_result.hand_landmarks[0] 

        for landmark_point in hand_landmarks:
            x_norm = landmark_point.x
            y_norm = landmark_point.y
            
            data_aux.append(x_norm)
            data_aux.append(y_norm)

            x_pixel = int(x_norm * W)
            y_pixel = int(y_norm * H)
            x_coords_in_frame.append(x_pixel)
            y_coords_in_frame.append(y_pixel)
        
        min_x_norm = min([lm.x for lm in hand_landmarks])
        min_y_norm = min([lm.y for lm in hand_landmarks])
        data_aux_normalized_for_model = []
        for i in range(0, len(data_aux), 2):
            data_aux_normalized_for_model.append(data_aux[i] - min_x_norm)
            data_aux_normalized_for_model.append(data_aux[i+1] - min_y_norm)

        x1 = int(min(x_coords_in_frame)) - 20
        y1 = int(min(y_coords_in_frame)) - 20
        x2 = int(max(x_coords_in_frame)) + 20
        y2 = int(max(y_coords_in_frame)) + 20
        
        x1, y1, x2, y2 = max(0, x1), max(0, y1), min(W, x2), min(H, y2)

        if len(data_aux_normalized_for_model) == 42: # Ensure enough data for prediction
            prediction = model.predict([np.asarray(data_aux_normalized_for_model)])
            predicted_character = str(prediction[0]) # prediction[0] is already the character string
        else:
            predicted_character = "" # No prediction if data is incomplete

        if predicted_character == previous_char:
            char_count += 1
        else:
            char_count = 0
        previous_char = predicted_character

        if char_count >= CHAR_THRESHOLD:
            sentence += predicted_character
            char_count = 0

        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 0), 4)
        cv2.putText(frame, predicted_character, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 3, cv2.LINE_AA)
    else:
        cv2.putText(frame, "No Hand Detected", (50, H // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2, cv2.LINE_AA)
        previous_char = ""
        char_count = 0

    cv2.rectangle(frame, (0, 0), (W, 70), (255, 255, 255), -1)
    cv2.putText(frame, "Sentence: " + sentence, (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 3, cv2.LINE_AA)

    cv2.imshow('frame', frame)
    key = cv2.waitKey(1) & 0xFF

    if key == ord('q') or key == 27:
        break
    elif key == ord('c'):
        sentence = ""
        print("Sentence cleared.")
    elif key == ord('s'):
        if sentence.strip() != "":
            print(f"Speaking: '{sentence}'")
            engine.say(sentence)
            engine.runAndWait()

landmarker.close() # Close the landmarker
cap.release()
cv2.destroyAllWindows()