# this version only follows a green object, no hand reading yet!
import cv2
import numpy as np
import serial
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
            if abs(servo_y - previous_angley) > 2:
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
    cv2.imshow("frame", frame)
    cv2.imshow("mask", mask)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
arduino.close()
cap.release()
cv2.destroyAllWindows()