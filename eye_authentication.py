# eye_authentication.py

import cv2
import os
import face_recognition
import numpy as np
import pyttsx3
import subprocess
from shutil import rmtree

LOCKED_FOLDER_PATH = "locked_folder"
ENROLLMENT_FILE = "enrollment_features.npy"

def detect_eyes(image):
    # Implementation of eye detection using face_recognition library
    face_locations = face_recognition.face_locations(image)
    
    for face_location in face_locations:
        top, right, bottom, left = face_location
        eyes_distance = right - left

        threshold_distance = 150  # Modify this based on your setup

        if eyes_distance < threshold_distance:
            cv2.rectangle(image, (left, top), (right, bottom), (0, 255, 0), 2)
            print("Eyes detected within threshold")  # Debugging checkpoint
            return True  # Eyes detected and within the threshold distance

    print("No eyes detected or not within threshold")  # Debugging checkpoint
    return False

def lock_folder():
    if os.path.exists(LOCKED_FOLDER_PATH):
        rmtree(LOCKED_FOLDER_PATH)
    os.makedirs(LOCKED_FOLDER_PATH)
    print("Folder locked.")

def unlock_folder():
    if os.path.exists(LOCKED_FOLDER_PATH):
        rmtree(LOCKED_FOLDER_PATH)
        print("Folder unlocked.")
    else:
        print("Folder is not locked.")

def enroll_face():
    cap = cv2.VideoCapture(0)

    face_samples = []
    labels = []
    label = 0

    print("Enrolling face. Look directly at the camera.")

    while len(face_samples) < 50:  # Capture 50 samples for enrollment
        ret, frame = cap.read()

        # Resize frame to speed up face recognition
        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)

        if detect_eyes(small_frame):
            face_encodings = face_recognition.face_encodings(small_frame)
            
            if len(face_encodings) > 0:
                face_samples.append(face_encodings[0])
                labels.append(label)

                cv2.rectangle(frame, (0, 0), (frame.shape[1], frame.shape[0]), (0, 255, 0), 2)

        cv2.imshow('Enrollment - Look directly at the camera', frame)

        if cv2.waitKey(1) == 27:  # Break the loop on ESC key press
            break

    cap.release()
    cv2.destroyAllWindows()

    # Convert face_samples and labels to numpy arrays
    face_samples = np.array(face_samples)
    labels = np.array(labels)

    # Ensure face_samples and labels are not empty before saving
    if len(face_samples) > 0 and len(labels) > 0:
        # Save the enrollment features
        np.save(ENROLLMENT_FILE, {"encodings": face_samples, "labels": labels})
        print("Face lock for the folder is set.")
    else:
        print("Failed to enroll face. Make sure faces are detected during enrollment.")

def authenticate_face():
    cap = cv2.VideoCapture(0)
    engine = pyttsx3.init()

    while True:
        ret, frame = cap.read()

        if detect_eyes(frame):
            try:
                # Load enrollment features
                enrollment_data = np.load(ENROLLMENT_FILE, allow_pickle=True).item()
                known_encodings = enrollment_data["encodings"]
                labels = enrollment_data["labels"]

                # Resize frame to speed up face recognition
                small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                
                face_encodings = face_recognition.face_encodings(small_frame)
                
                if len(face_encodings) > 0:
                    face_encoding = face_encodings[0]
                    
                    # Compare with known faces
                    matches = face_recognition.compare_faces(known_encodings, face_encoding)
                    
                    if True in matches:
                        label = labels[matches.index(True)]
                        print(f"Face recognized with label: {label}")
                        
                        engine.say(f"Authentication, Approved!")
                        engine.runAndWait()

                        unlock_folder()

                        # Open the locked folder using the default file explorer
                        subprocess.Popen(['explorer', LOCKED_FOLDER_PATH])

                        break  # Break out of the loop upon successful recognition
                    else:
                        print("Face not recognized.")
                        lock_folder()

                else:
                    print("No face encoding detected.")

            except FileNotFoundError:
                print("Enrollment features not found. Please enroll your face first.")

        cv2.imshow('Authentication - Press Q to exit', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()