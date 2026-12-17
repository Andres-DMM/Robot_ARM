void setup() {
  Serial.begin(9600);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  if(Serial.available() > 0){
    String command = Serial.readStringUntil('\n');
    command.trim();
    if(command == "HIGH"){
      digitalWrite(LED_BUILTIN, HIGH);
      Serial.println("Led is turned on!");
    }
    else  if(command == "LOW"){
      digitalWrite(LED_BUILTIN, LOW);
      Serial.println("Led is turned off");
    }
  }  
}
