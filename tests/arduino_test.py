import serial
from time import sleep
arduino = serial.Serial(port="COM11", baudrate=9600, timeout=1)
sleep(2)
while True:
    state = input("Enter your state: ").strip().upper()
    if state in ("HIGH", "LOW"):
        arduino.write(f"{state}\n".encode('utf-8'))
        response = arduino.read_until(b'\n').decode('utf-8').strip()
        print(f"Arduino says: {response}")
    else:
        print("input not in options")
        break
arduino.close()