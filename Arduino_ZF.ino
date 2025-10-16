#include <SPI.h>
#include <MFRC522.h>

#define red_led 4
#define green_led 5
#define buzzer_pin 7
#define relay_pin 3
#define SS_PIN 10
#define RST_PIN 9

MFRC522 rfid(SS_PIN, RST_PIN);

byte authorizedCard[4] = { 0xD1, 0x49, 0xB3, 0x05 }; 

bool face = false;
bool cardPresent = false;

void setup() {
  pinMode(red_led,OUTPUT);
  pinMode(green_led,OUTPUT);
  pinMode(relay_pin,OUTPUT);
  pinMode(buzzer_pin,OUTPUT);
  digitalWrite(red_led,HIGH);
  digitalWrite(green_led,HIGH);
  digitalWrite(buzzer_pin,LOW);
  digitalWrite(relay_pin,HIGH);
  Serial.begin(9600);
  SPI.begin();
  rfid.PCD_Init();
}

void loop() {
  // 1. Yüz komutu bekleniyor
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    if (command == "face" && !face) {
      face = true;
      digitalWrite(red_led,HIGH);
      digitalWrite(green_led,LOW);        
      Serial.println("Yüz onaylandı! Lütfen kartı okutun.");
    }
    if (command == "unauthorized") {
      face = false;
      digitalWrite(red_led,LOW);
      digitalWrite(green_led,HIGH);
      digitalWrite(relay_pin,HIGH);
      tone(buzzer_pin,330);
      delay(100);
      noTone(buzzer_pin);
      delay(100);
    }
  }

  // 2. Kart okuma debouncing ve mantığı
  if (face) {
    if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
      bool authorized = true;
      for (byte i = 0; i < 4; i++) {
        if (rfid.uid.uidByte[i] != authorizedCard[i]) {
          authorized = false;
          break;
        }
      }

      if (authorized) {
        digitalWrite(green_led, LOW);
        digitalWrite(red_led, HIGH);
        digitalWrite(relay_pin, LOW);   
        tone(buzzer_pin, 440);           
        delay(500);
        noTone(buzzer_pin);
        Serial.println("Kilit açıldı!");
        delay(2000);                     
        face = false; // Tekrar yüz bekle
        digitalWrite(green_led,HIGH);
        digitalWrite(red_led,HIGH);
        digitalWrite(relay_pin,HIGH);
      } else {
        digitalWrite(red_led, LOW);
        digitalWrite(green_led, HIGH);
        tone(buzzer_pin, 330);
        delay(500);
        noTone(buzzer_pin);
        Serial.println("Yetkisiz kart! Lütfen tekrar deneyin.");
      }

      // MODÜL SIFIRLAMA
      rfid.PICC_HaltA(); 
      rfid.PCD_StopCrypto1();0----
      // Kart çekilmeden tekrar okuma yapılmaz
      while (rfid.PICC_IsNewCardPresent() || rfid.PICC_ReadCardSerial()) {
        delay(50); // Kart çekilene kadar bekle
      }
    }
  }
  else {
    // Yüz onaylanmadan kart okursa
    if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
      digitalWrite(red_led, LOW);
      digitalWrite(green_led, HIGH);
      tone(buzzer_pin, 330);
      delay(400);
      noTone(buzzer_pin);
      Serial.println("Önce yüzünüzü okutun!");
      rfid.PICC_HaltA();
      rfid.PCD_StopCrypto1();
      while (rfid.PICC_IsNewCardPresent() || rfid.PICC_ReadCardSerial()) {
        delay(50); // Kart çekilene kadar bekle
      }
    }
  }
}