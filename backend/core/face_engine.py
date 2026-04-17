import face_recognition
import os
import numpy as np
import cv2

# -------- LOAD FACES --------
def load_faces():
    encodings = []
    names = []

    path = "data/faces"

    if not os.path.exists(path):
        return [], []

    for file in os.listdir(path):
        if file.endswith(".npy"):
            enc = np.load(os.path.join(path, file))
            encodings.append(enc)
            names.append(file.split(".")[0])

    return encodings, names


# -------- RECOGNITION --------
def recognize(frame, known_encodings, known_names):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    boxes = face_recognition.face_locations(rgb)
    encs = face_recognition.face_encodings(rgb, boxes)

    results = []

    for enc, box in zip(encs, boxes):
        matches = face_recognition.compare_faces(known_encodings, enc)
        name = "Unknown"

        if True in matches:
            name = known_names[matches.index(True)]

        results.append((name, box))

    return results