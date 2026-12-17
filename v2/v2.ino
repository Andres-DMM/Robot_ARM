#include <Servo.h>
Servo base;
Servo shoulder;
Servo wrist;
Servo gripper;
void setup() {
  Serial.begin(9600);
  base.attach(5);
  shoulder.attach(6);
  wrist.attach(7);
  gripper.attach(8);
  home();
}
// home position
void home(){
  wrist.write(90);
  base.write(90);
  shoulder.write(90);
  gripper.write(150);
}
void loop() {
  if(Serial.available() > 0){
    String command = Serial.readStringUntil('\n');
    command.trim();
    if (command.startsWith("BASE")) {
      String valuex_str = command.substring(5);
      int val_x = valuex_str.toInt();
      base.write(val_x);
    }
    if (command.startsWith("SHOULDER")) {
      String valuey_str = command.substring(9);
      int val_y = valuey_str.toInt();
      shoulder.write(val_y);
      wrist.write(val_y);
    }
    if (command.startsWith("GRIPPER")) {
      String instruction = command.substring(8);
      if (instruction == "OPEN HAND") {
        gripper.write(150);
      }
      else if (instruction == "FIST") {
        gripper.write(80);
      }
    }
  }
}
