
import cv2
import mediapipe as mp
import time

# MediaPipe Task API
BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
RunningMode = mp.tasks.vision.RunningMode

# Configure model
options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path="hand_landmarker.task"
    ),
    running_mode=RunningMode.VIDEO,
    num_hands=1
)

landmarker = HandLandmarker.create_from_options(options)

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )
    timestamp = int(time.time() * 1000)
    result = landmarker.detect_for_video(
        mp_image,
        timestamp
    )
    if result.hand_landmarks:
        for hand in result.hand_landmarks:
            fingers = [
                (8, 6),
                (12, 10),
                (16, 14),
                (20, 18)
            ]
            extended = 0
            for tip, pip in fingers:
                if hand[tip].y < hand[pip].y:
                    extended += 1
            if extended >= 3:
                gesture = "OPEN HAND"
            else:
                gesture = "CLOSED HAND"

            cv2.putText(frame, gesture, (30, 60), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (0, 255, 0), 2)

            # Draw landmarks
            for point in hand:
                x = int(point.x * frame.shape[1])
                y = int(point.y * frame.shape[0])

                cv2.circle(frame, (x, y), 4, (0, 255, 0), -1)

    cv2.imshow("Hand Landmarker", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
landmarker.close()
cv2.destroyAllWindows()
