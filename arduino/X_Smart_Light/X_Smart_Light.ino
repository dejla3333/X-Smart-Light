const int RED_LED = 4;
const int GREEN_LED = 5;
const int WHITE_LED = 6;

void setup() {
  pinMode(RED_LED, OUTPUT);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(WHITE_LED, OUTPUT);

  Serial.begin(9600);
  Serial.setTimeout(100);

  digitalWrite(RED_LED, LOW);
  digitalWrite(GREEN_LED, LOW);
  digitalWrite(WHITE_LED, LOW);

  Serial.println("SYSTEM_READY");
}

void reportLight(const char* name, bool state) {
  Serial.print("OK ");
  Serial.print(name);
  Serial.println(state ? " ON" : " OFF");
}

void loop() {
  if (!Serial.available()) return;

  String command = Serial.readStringUntil('\\n');
  command.trim();
  command.toUpperCase();

  if (command == "RED_ON") {
    digitalWrite(RED_LED, HIGH);
    reportLight("RED", true);
  } else if (command == "RED_OFF") {
    digitalWrite(RED_LED, LOW);
    reportLight("RED", false);
  } else if (command == "GREEN_ON") {
    digitalWrite(GREEN_LED, HIGH);
    reportLight("GREEN", true);
  } else if (command == "GREEN_OFF") {
    digitalWrite(GREEN_LED, LOW);
    reportLight("GREEN", false);
  } else if (command == "WHITE_ON") {
    digitalWrite(WHITE_LED, HIGH);
    reportLight("WHITE", true);
  } else if (command == "WHITE_OFF") {
    digitalWrite(WHITE_LED, LOW);
    reportLight("WHITE", false);
  } else if (command == "ALL_ON") {
    digitalWrite(RED_LED, HIGH);
    digitalWrite(GREEN_LED, HIGH);
    digitalWrite(WHITE_LED, HIGH);
    Serial.println("OK ALL ON");
  } else if (command == "ALL_OFF") {
    digitalWrite(RED_LED, LOW);
    digitalWrite(GREEN_LED, LOW);
    digitalWrite(WHITE_LED, LOW);
    Serial.println("OK ALL OFF");
  } else {
    Serial.println("ERROR UNKNOWN COMMAND");
  }
}
