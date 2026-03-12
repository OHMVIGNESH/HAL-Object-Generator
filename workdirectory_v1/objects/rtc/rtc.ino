#include <medgpt.h>

NodeManager nodeManager;
rtc rtcSensor(5, 6);

void setup() {
  Serial.begin(115200);
  delay(1000);

  Serial.println("\n=== RTC DS1307 Test ===");
  Serial.println("Initializing...");

  nodeManager.registerNode(&rtcSensor);

  if (nodeManager.initAll()) {
    Serial.println("✓ RTC initialized successfully");
  } else {
    Serial.println("✗ Initialization failed");
    return;
  }

  // Check if RTC is running
  if (rtcSensor.isRunning()) {
    Serial.println("✓ RTC is running");
  } else {
    Serial.println("⚠ RTC was not running - time has been set to compile time");
  }

  Serial.println("Starting test...\n");
}

void loop() {
  nodeManager.updateAll();

  // Display current date and time
  Serial.println("=== Current Date & Time ===");
  
  Serial.print("Full DateTime: ");
  Serial.println(rtcSensor.getDateTimeString());
  
  Serial.print("Date: ");
  Serial.println(rtcSensor.getDateString());
  
  Serial.print("Time: ");
  Serial.println(rtcSensor.getTimeString());
  
  // Display individual components
  Serial.println("\n=== Individual Components ===");
  Serial.print("Year: ");
  Serial.println(rtcSensor.getYear());
  
  Serial.print("Month: ");
  Serial.println(rtcSensor.getMonth());
  
  Serial.print("Day: ");
  Serial.println(rtcSensor.getDay());
  
  Serial.print("Hour: ");
  Serial.println(rtcSensor.getHour());
  
  Serial.print("Minute: ");
  Serial.println(rtcSensor.getMinute());
  
  Serial.print("Second: ");
  Serial.println(rtcSensor.getSecond());
  
  Serial.print("\nRaw Value: ");
  Serial.println(rtcSensor.getRawValue());
  
  Serial.println("\n---");
  delay(2000);
}