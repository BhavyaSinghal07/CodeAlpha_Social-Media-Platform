# Sign Language Detector

A Python-based real-time Sign Language Recognition system that detects hand gestures (A–Z + SPACE), builds sentences, and converts them to speech.

This project uses OpenCV, MediaPipe, and RandomForest to detect hand landmarks and classify gestures.

## Features

*   Detects all alphabet letters (A-Z) and a SPACE gesture.
*   Builds sentences in real time from detected letters.
*   Text-to-speech conversion of the sentence.
*   Live preview of detected hand and gesture.
*   Configurable data collection and model training parameters.
*   Improved user experience during data collection and inference.

## Project Structure
```
Sign_language_detector/
│
├── collect_img.py          # Collect hand gesture images
├── create_dataset.py       # Extract hand landmarks and create dataset
├── train_classifier.py     # Train RandomForest model
├── inference_classifier.py # Real-time detection and TTS
├── data/                   # Collected images (e.g., data/A, data/B)
├── data.pickle             # Saved dataset with landmarks
├── model.p                 # Trained model
└── README.md
```

## Setup Instructions

1.  **Clone the project or download files to your local machine.**

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    .\venv\Scripts\activate   # On Windows
    # source venv/bin/activate # On macOS/Linux
    ```

3.  **Install required packages:**
    ```bash
    pip install opencv-python mediapipe numpy scikit-learn pyttsx3 tqdm
    ```
    *(Note: Specific versions of mediapipe, scikit-learn, etc. can be found in `requirements.txt`)*

## Steps to Run

The workflow consists of four main steps:

### 1. Collect Images (`collect_img.py`)

This script helps you collect image data for each sign class. It offers an interactive interface with clear prompts and key controls.

**Usage:**
```bash
python collect_img.py [--data_dir DATA_DIR] [--dataset_size DATASET_SIZE]
```
*   `--data_dir`: Directory to store the collected images (default: `./data`).
*   `--dataset_size`: Number of images to collect for each class (default: `100`).

**Example:**
```bash
python collect_img.py --data_dir my_sign_data --dataset_size 150
```

**Interactive Controls during Collection:**
*   **"Ready to collect for X? Press 'Q' to start."**: Press `Q` to begin the 3-second countdown and start capturing images for the current class.
*   **"Press 'Q' to skip this class, 'E' to exit all collection."**:
    *   During image collection for a class, press `Q` to stop collecting for the current class and move to the next one.
    *   Press `E` at any point to exit the entire data collection process cleanly.
*   The script will display a countdown before starting and show "No Hand Detected" if a hand isn't found.

### 2. Create Dataset (`create_dataset.py`)

This script processes the collected images, extracts hand landmarks using MediaPipe, normalizes the data, and saves it into a `.pickle` file.

**Usage:**
```bash
python create_dataset.py [--data_dir DATA_DIR] [--output_file OUTPUT_FILE]
```
*   `--data_dir`: Directory containing the collected image data (default: `./data`).
*   `--output_file`: Name of the output pickle file (default: `data.pickle`).

**Example:**
```bash
python create_dataset.py --data_dir my_sign_data --output_file my_dataset.pickle
```
*   A progress bar (powered by `tqdm`) will be displayed during processing.

### 3. Train Model (`train_classifier.py`)

This script trains a `RandomForestClassifier` model using the generated dataset, evaluates its performance, and saves the trained model.

**Usage:**
```bash
python train_classifier.py [--data_file DATA_FILE] [--model_file MODEL_FILE] [--n_estimators N_ESTIMATORS] [--max_depth MAX_DEPTH] [--random_state RANDOM_STATE]
```
*   `--data_file`: Path to the input data pickle file (default: `./data.pickle`).
*   `--model_file`: Path to save the trained model pickle file (default: `model.p`).
*   `--n_estimators`: Number of trees in the random forest (default: `100`).
*   `--max_depth`: Maximum depth of the tree (default: `None` - unlimited).
*   `--random_state`: Random state for reproducibility (default: `42`).

**Example:**
```bash
python train_classifier.py --data_file my_dataset.pickle --model_file my_model.p --n_estimators 200 --max_depth 10
```
*   The script will print accuracy and a detailed classification report.

### 4. Run Real-Time Detection (`inference_classifier.py`)

This script uses the trained model to perform real-time sign language detection from your webcam feed.

**Usage:**
```bash
python inference_classifier.py [--model_file MODEL_FILE] [--char_threshold CHAR_THRESHOLD]
```
*   `--model_file`: Path to the trained model pickle file (default: `./model.p`).
*   `--char_threshold`: Number of consecutive identical predictions required to accumulate a character into the sentence (default: `5`).

**Example:**
```bash
python inference_classifier.py --model_file my_model.p --char_threshold 7
```

**Interactive Controls during Detection:**
*   The webcam feed is mirrored for a more intuitive user experience.
*   A bounding box highlights the detected hand, and the predicted character is displayed.
*   "No Hand Detected" message appears if no hand is recognized.
*   The accumulated sentence is prominently displayed.
*   **`q` or `Esc`**: Quit the program and safely release camera.
*   **`c`**: Clear the current sentence.
*   **`s`**: Speak the current sentence aloud using text-to-speech.

## Skills Learned

*   **Computer Vision:** Hand detection and landmark extraction using MediaPipe.
*   **Machine Learning:** Training a RandomForest classifier to recognize gestures.
*   **Real-Time Systems:** Using OpenCV for live video capture and prediction.
*   **Text-to-Speech Integration:** Converting recognized gestures into spoken words.
*   **Robust Command-Line Interface:** Utilizing `argparse` for flexible script execution.
*   **Improved User Experience:** Interactive prompts, progress indicators, and intuitive visual feedback.

## Future Enhancements

*   Extend detection to full words or phrases, not just individual letters.
*   Add more gestures for punctuation or commands.
*   Improve accuracy by using deep learning models (CNN or LSTM).
*   Implement dynamic loading of `labels_dict` from training data.
