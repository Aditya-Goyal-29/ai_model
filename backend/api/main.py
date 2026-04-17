import cv2
from backend.core.face_engine import load_faces, recognize
from backend.core.attendance import mark_attendance

# Load known faces
known_encodings, known_names = load_faces()

# Start camera
cap = cv2.VideoCapture(0)

print("[INFO] Camera started. Press Q to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Recognize faces
    results = recognize(frame, known_encodings, known_names)

    for name, (top, right, bottom, left) in results:
        # Mark attendance
        if name != "Unknown":
            mark_attendance(name)

        # Draw box
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        cv2.putText(frame, name, (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    # Show camera
    cv2.imshow("AI Attendance System", frame)

    # Exit on Q
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()