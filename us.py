from gpiozero import LED
from time import sleep

led = LED(18)  # Change to an available GPIO pin
try:
    while True:
        led.on()
        sleep(1)
        led.off()
        sleep(1)
except KeyboardInterrupt:
    pass