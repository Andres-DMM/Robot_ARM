import cv2
import numpy as np
import serial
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

previous_timestamp = 0
last_gesture = None

connections = [
    (0,1), (1,2), (2,3), (3,4),
    (0,5), (5,6), (6,7), (7,8),
    (5,9), (9,10), (10,11), (11,12),
    (9,13), (13,14), (14,15), (15,16),
    (13,17), (17,18), (18,19), (19,20),
    (0,17)
]

cap = cv2.VideoCapture(0)

LOWER_GREEN = np.array([36, 45, 85], dtype=np.uint8)
UPPER_GREEN = np.array([84, 205, 255], dtype=np.uint8)
arduino = serial.Serial(port="COM11", baudrate=9600, timeout=1)
previous_anglex = -1
previous_angley = -1
while True:
    ret, frame = cap.read()
    if not ret:
        break
    # Get the height and width of the video frame in pixels (ignoring the 3 color channels)
    frame_h, frame_w = frame.shape[:2]
    # change from BGR to HSV and then find contours
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(image, LOWER_GREEN, UPPER_GREEN)
    countours, hierarchy = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for contour in countours:
        if cv2.contourArea(contour) > 1000:
            largest_contour = max(countours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest_contour)
            # get the center of the object
            cx = x + w // 2
            cy = y + h // 2
            # Map the pixel coordinates (cx, cy) to servo motor angles (0 to 180 degrees)
            # X is inverted [180, 0] so the servo pans left/right to match the mirrored camera view
            servo_x = int(np.interp(cx, [0, frame_w], [180, 0]))
            servo_y = int(np.interp(cy, [0, frame_h], [0, 180]))
            #check if it has changed more than 2 degrees
            if abs(servo_x - previous_anglex) > 2:
                arduino.write(f"BASE {servo_x}\n".encode('utf-8'))
                print(f"sent {servo_x}")
            if abs(servo_y - previous_angley) > 4:
                arduino.write(f"SHOULDER {servo_y}\n".encode('utf-8'))
                print(f"sent {servo_y}")
            # state new current values
            previous_anglex = servo_x
            previous_angley = servo_y
            # display
            cv2.rectangle(frame, (x,y), (x+w, y+h), (0, 255, 0), 3)
            cv2.circle(frame, (cx, cy), 5, (0, 255, 255), -1)
            cv2.putText(frame, f"{servo_x} and {servo_y}", (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
    # SYSTEM 2: MEDIAPIPE HAND DETECTION
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=rgb
    )
    # VIDEO timestamps must increase every frame
    timestamp = time.monotonic_ns() // 1_000_000
    if timestamp <= previous_timestamp:
        timestamp = previous_timestamp + 1
    previous_timestamp = timestamp
    result = landmarker.detect_for_video(
        mp_image,
        timestamp
    )
    gesture = "NO HAND"
    if result.hand_landmarks:
        for hand in result.hand_landmarks:
            # Index, middle, ring and pinky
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
            # Three gesture states
            if extended >= 3:
                gesture = "OPEN HAND"
            elif extended <= 2:
                gesture = "FIST"
            # Draw connections
            for start, end in connections:
                p1 = (
                    int(hand[start].x * frame_w),
                    int(hand[start].y * frame_h)
                )
                p2 = (
                    int(hand[end].x * frame_w),
                    int(hand[end].y * frame_h)
                )
                cv2.line(frame, p1, p2, (255, 0, 0), 2)
            # Draw landmarks
            for point in hand:
                px = int(point.x * frame_w)
                py = int(point.y * frame_h)
                cv2.circle(frame, (px, py), 4, (0, 255, 0), -1)
            cv2.putText(
                frame,
                f"{gesture} | Fingers: {extended}",
                (30, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 0),
                2
            )
            if last_gesture != gesture:
                arduino.write(f"GRIPPER {gesture}\n".encode('utf-8'))
                last_gesture = gesture
    else:
        cv2.putText(
            frame,
            "NO HAND",
            (30, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )
    cv2.imshow("Combined", frame)
    cv2.imshow("mask", mask)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
arduino.close()
cap.release()
cv2.destroyAllWindows()