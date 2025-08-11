# Import packages
from imutils.video import VideoStream
from imutils.video import FPS
import numpy as np
import argparse
import imutils
import time
import cv2
import pyttsx3  # Import pyttsx3 library for text-to-speech
import RPi.GPIO as GPIO  # Import RPi.GPIO for Raspberry Pi GPIO control

# Initialize the pyttsx3 engine
engine = pyttsx3.init()

# GPIO pin setup for Ultrasonic sensor
TRIG_PIN = 17  # GPIO pin for TRIG
ECHO_PIN = 18  # GPIO pin for ECHO

# Setup GPIO pins for the ultrasonic sensor
GPIO.setmode(GPIO.BCM)
GPIO.setup(TRIG_PIN, GPIO.OUT)
GPIO.setup(ECHO_PIN, GPIO.IN)
GPIO.output(TRIG_PIN, False)

# Function to measure distance from ultrasonic sensor
def measure_distance(TRIG, ECHO):
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)

    while GPIO.input(ECHO) == 0:
        pulse_start = time.time()

    while GPIO.input(ECHO) == 1:
        pulse_end = time.time()

    pulse_duration = pulse_end - pulse_start
    distance = pulse_duration * 17150  # Speed of sound = 34300 cm/s
    distance = round(distance, 2)
    return distance

# Construct the argument parse and parse the arguments
ap = argparse.ArgumentParser()
ap.add_argument("-p", "--prototxt", required=True,
    help="path to Caffe 'deploy' prototxt file")
ap.add_argument("-m", "--model", required=True,
    help="path to Caffe pre-trained model")
ap.add_argument("-c", "--confidence", type=float, default=0.2,
    help="minimum probability to filter weak predictions")
args = vars(ap.parse_args())

# Initialize the list of class labels MobileNet SSD was trained to detect, then generate a set of bounding box colors for each class
CLASSES = ["aeroplane", "background", "bicycle", "bird", "boat",
           "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
           "dog", "horse", "motorbike", "person", "pottedplant", "sheep",
           "sofa", "train", "tvmonitor"]

COLORS = np.random.uniform(0, 255, size=(len(CLASSES), 3))

# Load the serialized model from disk
print("[INFO] loading model...")
net = cv2.dnn.readNetFromCaffe(args["prototxt"], args["model"])

# Initialize the video stream and allow the camera sensor to warm up
print("[INFO] starting video stream...")
vs = VideoStream(src=0).start()
time.sleep(1.0)  # Reduced sleep time for faster startup

# Start the FPS throughput estimator
fps = FPS().start()

# Loop over the frames from the video stream
while True:
    # Measure distance from the ultrasonic sensor
    distance = measure_distance(TRIG_PIN, ECHO_PIN)

    # Only proceed if the detected object is within 60 cm
    if distance < 60:
        # Grab the frame from the threaded video stream and resize it to have a maximum width of 400 pixels
        frame = vs.read()
        frame = imutils.resize(frame, width=400)

        # Grab the frame dimensions and convert it to a blob
        (h, w) = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 0.007843, (300, 300), 127.5)

        # Pass the blob through the network and obtain the detections and predictions
        net.setInput(blob)
        predictions = net.forward()

        # Initialize variables to store detected object info
        object_in_front = False

        # Loop over the detections
        for i in np.arange(0, predictions.shape[2]):
            # Extract the confidence (i.e., probability) associated with the prediction
            confidence = predictions[0, 0, i, 2]

            # Filter out weak detections by ensuring the confidence is greater than the minimum confidence
            if confidence > args["confidence"]:
                # Extract the index of the class label from the detections, then compute the (x, y)-coordinates of the bounding box for the object
                idx = int(predictions[0, 0, i, 1])
                box = predictions[0, 0, i, 3:7] * np.array([w, h, w, h])
                (startX, startY, endX, endY) = box.astype("int")

                # Determine the center position of the bounding box
                centerX = (startX + endX) // 2

                # Define a central region where we consider the object "in front"
                center_threshold = 100  # Adjust this threshold as needed

                # Check if the detected object is in the front
                if abs(centerX - w // 2) < center_threshold:
                    object_in_front = True
                    # Give a voice output indicating the object in front
                    direction = f"{CLASSES[idx]} detected in front. Please turn left or right."
                    engine.say(direction)
                    engine.runAndWait()

                # Check if the object is to the left or right of the center
                elif centerX < w // 2 - center_threshold:
                    direction = f"{CLASSES[idx]} detected to the left. Please turn left."
                    engine.say(direction)
                    engine.runAndWait()

                elif centerX > w // 2 + center_threshold:
                    direction = f"{CLASSES[idx]} detected to the right. Please turn right."
                    engine.say(direction)
                    engine.runAndWait()

                # Display the prediction
                label = "{}: {:.2f}%".format(CLASSES[idx], confidence * 100)
                print("Object detected:", label)
                cv2.rectangle(frame, (startX, startY), (endX, endY), COLORS[idx], 2)
                y = startY - 15 if startY - 15 > 15 else startY + 15
                cv2.putText(frame, label, (startX, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS[idx], 2)

        # Show the output frame
        cv2.imshow("Frame", frame)
        key = cv2.waitKey(1) & 0xFF

        # If the q key was pressed, break from the loop
        if key == ord("q"):
            break

        # Update the FPS counter
        fps.update()

# Stop the timer and display FPS information
fps.stop()
print("[INFO] elapsed time: {:.2f}".format(fps.elapsed()))
print("[INFO] approx. FPS: {:.2f}".format(fps.fps()))

# Cleanup
cv2.destroyAllWindows()
vs.stop()
GPIO.cleanup()  # Cleanup GPIO pins