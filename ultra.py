import RPi.GPIO as GPIO
import time

# Set up GPIO mode
GPIO.setmode(GPIO.BCM)  # Use BCM numbering
LED_PIN = 17  # GPIO pin number where the LED is connected

# Set up the LED pin as output
GPIO.setup(LED_PIN, GPIO.OUT)

try:
    # Turn on the LED
    GPIO.output(LED_PIN, GPIO.HIGH)
    print("LED is ON")

    # Keep the LED on for 5 seconds
    time.sleep(5)

    # Optionally, turn off the LED
    GPIO.output(LED_PIN, GPIO.LOW)
    print("LED is OFF")

except KeyboardInterrupt:
    print("Program interrupted by user")

finally:
    # Clean up GPIO settings
    GPIO.cleanup()
    print("GPIO cleanup complete")
