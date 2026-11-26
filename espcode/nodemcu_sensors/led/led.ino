#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <DHT.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

// ========================================
// Wi-Fi
// ========================================

const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// ========================================
// Flask Server
// ========================================

const char* SERVER_URL = "http://YOUR_SERVER_IP:5000/sensor-data";

const char* RAID_STATUS_URL = "http://YOUR_SERVER_IP:5000/raid-status";

// ========================================
// DHT11
// ========================================

#define DHT_PIN D7
#define DHT_TYPE DHT11

DHT dht(DHT_PIN, DHT_TYPE);

// ========================================
// HC-SR04
// ========================================

#define TRIG_PIN D5
#define ECHO_PIN D6

// ========================================
// Soil Moisture
// ========================================

#define SOIL_PIN A0

// ========================================
// MQ2
// ========================================

#define MQ2_PIN D0

// ========================================
// LCD
// ========================================

#define LCD_SDA D2
#define LCD_SCL D1

LiquidCrystal_I2C lcd(0x27, 16, 2);

// ========================================
// Sensor Variables
// ========================================

float temperature = 0;
float humidity = 0;
float distance = -1;

int soilValue = 0;
int mq2Value = 1;

// ========================================
// RAID Status Variables
// ========================================

bool dOnline = false;
bool eOnline = false;
bool fOnline = false;
bool gOnline = false;

String raidStatus = "UNKNOWN";

// ========================================
// LCD Page
// ========================================

int currentPage = 0;

unsigned long lastPageChange = 0;

const unsigned long PAGE_INTERVAL = 3000;


// ========================================
// Read Distance
// ========================================

float readDistance() {

    digitalWrite(TRIG_PIN, LOW);
    delayMicroseconds(2);

    digitalWrite(TRIG_PIN, HIGH);
    delayMicroseconds(10);

    digitalWrite(TRIG_PIN, LOW);

    long duration = pulseIn(ECHO_PIN, HIGH, 30000);

    if (duration == 0) {
        return -1;
    }

    return duration * 0.0343 / 2;
}


// ========================================
// Get RAID Status
// ========================================

void updateRaidStatus() {

    if (WiFi.status() != WL_CONNECTED) {

        raidStatus = "UNKNOWN";

        return;
    }

    WiFiClient client;

    HTTPClient http;

    http.begin(client, RAID_STATUS_URL);

    int httpResponseCode = http.GET();

    Serial.println();
    Serial.println("=== RAID STATUS ===");

    Serial.print("HTTP Response Code: ");
    Serial.println(httpResponseCode);

    if (httpResponseCode > 0) {

        String response = http.getString();

        Serial.print("RAID Response: ");
        Serial.println(response);

        dOnline = response.indexOf("\"D\":\"ONLINE\"") >= 0;
        eOnline = response.indexOf("\"E\":\"ONLINE\"") >= 0;
        fOnline = response.indexOf("\"F\":\"ONLINE\"") >= 0;
        gOnline = response.indexOf("\"G\":\"ONLINE\"") >= 0;

        if (response.indexOf("\"status\":\"HEALTHY\"") >= 0) {

            raidStatus = "OK";

        }
        else if (response.indexOf("\"status\":\"DEGRADED\"") >= 0) {

            raidStatus = "DEG";

        }
        else {

            raidStatus = "FAIL";
        }

    }
    else {

        Serial.print("RAID Status Request Failed: ");
        Serial.println(http.errorToString(httpResponseCode));

        raidStatus = "UNKNOWN";
    }

    http.end();
}


// ========================================
// LCD Page 1 - RAID
// ========================================

void showRaidPage() {

    lcd.clear();

    lcd.setCursor(0, 0);

    lcd.print("D:");
    lcd.print(dOnline ? "ON " : "OFF");

    lcd.print("E:");
    lcd.print(eOnline ? "ON " : "OFF");

    lcd.print("F:");
    lcd.print(fOnline ? "ON" : "OFF");


    lcd.setCursor(0, 1);

    lcd.print("G:");
    lcd.print(gOnline ? "ON " : "OFF");

    lcd.print(" RAID:");
    lcd.print(raidStatus);
}


// ========================================
// LCD Page 2 - Temperature/Humidity
// ========================================

void showTemperaturePage() {

    lcd.clear();

    lcd.setCursor(0, 0);

    lcd.print("T:");
    lcd.print(temperature, 1);
    lcd.print((char)223);
    lcd.print("C");


    lcd.setCursor(0, 1);

    lcd.print("Humidity:");
    lcd.print(humidity, 1);
    lcd.print("%");
}


// ========================================
// LCD Page 3 - Distance/Soil
// ========================================

void showDistanceSoilPage() {

    lcd.clear();

    lcd.setCursor(0, 0);

    lcd.print("DIST:");

    if (distance < 0) {

        lcd.print("ERROR");

    }
    else {

        lcd.print(distance, 1);
        lcd.print("cm");
    }


    lcd.setCursor(0, 1);

    lcd.print("SOIL:");
    lcd.print(soilValue);
}


// ========================================
// LCD Page 4 - MQ2
// ========================================

void showMQ2Page() {

    lcd.clear();

    lcd.setCursor(0, 0);

    lcd.print("MQ2:");

    if (mq2Value == LOW) {

        lcd.print("DETECTED");

    }
    else {

        lcd.print("NOT DET");
    }


    lcd.setCursor(0, 1);

    if (raidStatus == "OK") {

        lcd.print("Sensors: OK");

    }
    else {

        lcd.print("RAID:");
        lcd.print(raidStatus);
    }
}


// ========================================
// Update LCD Page
// ========================================

void updateLCD() {

    if (millis() - lastPageChange < PAGE_INTERVAL) {

        return;
    }

    lastPageChange = millis();

    currentPage++;

    if (currentPage > 3) {

        currentPage = 0;
    }


    switch (currentPage) {

        case 0:

            showRaidPage();

            break;


        case 1:

            showTemperaturePage();

            break;


        case 2:

            showDistanceSoilPage();

            break;


        case 3:

            showMQ2Page();

            break;
    }
}


// ========================================
// Send Sensor Data
// ========================================

void sendSensorData() {

    if (WiFi.status() != WL_CONNECTED) {

        return;
    }

    String jsonData = "{";

    jsonData += "\"temperature\":";
    jsonData += String(temperature, 2);

    jsonData += ",\"humidity\":";
    jsonData += String(humidity, 2);

    jsonData += ",\"distance\":";
    jsonData += String(distance, 2);

    jsonData += ",\"soil_moisture\":";
    jsonData += String(soilValue);

    jsonData += ",\"mq2\":";
    jsonData += String(mq2Value);

    jsonData += "}";


    Serial.println();
    Serial.println("=== JSON DATA ===");
    Serial.println(jsonData);


    WiFiClient client;

    HTTPClient http;

    http.begin(client, SERVER_URL);

    http.addHeader(
        "Content-Type",
        "application/json"
    );


    int httpResponseCode = http.POST(jsonData);


    Serial.print("HTTP Response Code: ");
    Serial.println(httpResponseCode);


    if (httpResponseCode > 0) {

        String response = http.getString();

        Serial.print("Server Response: ");
        Serial.println(response);
    }
    else {

        Serial.print("HTTP Request Failed: ");

        Serial.println(
            http.errorToString(httpResponseCode)
        );
    }


    http.end();
}


// ========================================
// Setup
// ========================================

void setup() {

    Serial.begin(115200);


    // DHT
    dht.begin();


    // HC-SR04
    pinMode(TRIG_PIN, OUTPUT);
    pinMode(ECHO_PIN, INPUT);


    // Soil
    pinMode(SOIL_PIN, INPUT);


    // MQ2
    pinMode(MQ2_PIN, INPUT);


    // LCD
    Wire.begin(LCD_SDA, LCD_SCL);

    lcd.init();

    // Explicit backlight ON
    lcd.backlight();

    lcd.clear();

    lcd.setCursor(0, 0);
    lcd.print("IoT RAID 10");

    lcd.setCursor(0, 1);
    lcd.print("Starting...");

    delay(2000);


    // Wi-Fi
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

    Serial.print("Connecting to Wi-Fi");

    while (WiFi.status() != WL_CONNECTED) {

        delay(500);

        Serial.print(".");
    }


    Serial.println();

    Serial.println("Wi-Fi Connected");

    Serial.print("NodeMCU IP: ");
    Serial.println(WiFi.localIP());


    // Get initial RAID status
    updateRaidStatus();


    // Show RAID page immediately
    showRaidPage();

    lastPageChange = millis();
}


// ========================================
// Main Loop
// ========================================

void loop() {

    // ========================================
    // Wi-Fi Check
    // ========================================

    if (WiFi.status() != WL_CONNECTED) {

        Serial.println("Wi-Fi Disconnected");

        lcd.clear();

        lcd.setCursor(0, 0);
        lcd.print("WiFi OFFLINE");

        lcd.setCursor(0, 1);
        lcd.print("RAID UNKNOWN");

        delay(2000);

        return;
    }


    // ========================================
    // Read Sensors
    // ========================================

    float newTemperature = dht.readTemperature();

    float newHumidity = dht.readHumidity();

    float newDistance = readDistance();

    int newSoilValue = analogRead(SOIL_PIN);

    int newMQ2Value = digitalRead(MQ2_PIN);


    // ========================================
    // DHT Validation
    // ========================================

    if (!isnan(newTemperature) && !isnan(newHumidity)) {

        temperature = newTemperature;
        humidity = newHumidity;

    }
    else {

        Serial.println("DHT11 reading failed");
    }


    distance = newDistance;

    soilValue = newSoilValue;

    mq2Value = newMQ2Value;


    // ========================================
    // Serial Sensor Output
    // ========================================

    Serial.println();

    Serial.println("=== SENSOR DATA ===");

    Serial.print("Temperature: ");
    Serial.print(temperature);
    Serial.println(" C");

    Serial.print("Humidity: ");
    Serial.print(humidity);
    Serial.println(" %");

    Serial.print("Distance: ");
    Serial.print(distance);
    Serial.println(" cm");

    Serial.print("Soil Moisture: ");
    Serial.println(soilValue);

    Serial.print("MQ2 Smoke/Gas: ");

    if (mq2Value == LOW) {

        Serial.println("DETECTED");

    }
    else {

        Serial.println("NOT DETECTED");
    }


    // ========================================
    // Send Data to Flask
    // ========================================

    sendSensorData();


    // ========================================
    // Update RAID Status
    // ========================================

    updateRaidStatus();


    // ========================================
    // Update LCD Pages
    // ========================================

    updateLCD();


    delay(5000);
}
