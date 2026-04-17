import cv2
import os
import face_recognition

# 👤 Change name if needed
name = input("Enter your name: ").strip()
if name == "":
    name = "test_user"

print(f"[INFO] Registering face for: {name}")

# 📁 Create folders if not exist
os.makedirs("data/images", exist_ok=True)
os.makedirs("data/faces", exist_ok=True)

# 📸 Start camera
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("[ERROR] Cannot access camera")
    exit()

print("[INFO] Camera started. Look at camera...")

while True:
    ret, frame = cap.read()
    if not ret:
        print("[ERROR] Failed to grab frame")
        break

    # Show camera
    cv2.imshow("Register Face", frame)

    # Automatically capture after showing frame
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    face_locations = face_recognition.face_locations(rgb_frame)

    if len(face_locations) > 0:
        print("[INFO] Face detected. Capturing...")

        # Save image
        img_path = f"data/images/{name}.jpg"
        cv2.imwrite(img_path, frame)
        print(f"[SUCCESS] Image saved at {img_path}")

        # Encode face
        encodings = face_recognition.face_encodings(rgb_frame, face_locations)

        if len(encodings) > 0:
            encoding_path = f"data/faces/{name}.npy"
            import numpy as np
            np.save(encoding_path, encodings[0])
            print(f"[SUCCESS] Encoding saved at {encoding_path}")
        else:
            print("[WARNING] No encoding generated")

        break

    # Press Q to quit manually
    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("[INFO] Exiting...")
        break

cap.release()
cv2.destroyAllWindows()

print("[DONE] Face registration complete!")