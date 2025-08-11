from PIL import Image
import pytesseract
import cv2
import numpy as np
import pyttsx3

# Set the path to the Tesseract executable (adjust for Raspberry Pi)
pytesseract.pytesseract.tesseract_cmd = r'/usr/bin/tesseract'

# Initialize the text-to-speech engine
engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1)

font_scale = 1.5
font = cv2.FONT_HERSHEY_PLAIN

# Attempt to open camera at index 1, fallback to index 0 if not available
cap = cv2.VideoCapture(1)
if not cap.isOpened():
    cap = cv2.VideoCapture(0)
if not cap.isOpened():
    raise IOError("Cannot open camera")

cntr = 0
while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to capture frame from camera. Exiting...")
        break

    cntr += 1
    if (cntr % 20) == 0:
        # Get dimensions of the frame
        imgH, imgW, _ = frame.shape

        # Extract text from the frame using pytesseract
        try:
            imgchar = pytesseract.image_to_string(frame)
            imgboxes = pytesseract.image_to_boxes(frame)
        except pytesseract.pytesseract.TesseractNotFoundError:
            print("Tesseract OCR is not found. Please check the installation.")
            break

        # Draw bounding boxes around detected text
        for box in imgboxes.splitlines():
            box = box.split(' ')
            x, y, w, h = int(box[1]), int(box[2]), int(box[3]), int(box[4])
            cv2.rectangle(frame, (x, imgH - y), (w, imgH - h), (0, 0, 255), 3)

        # Put the detected text on the frame
        cv2.putText(frame, imgchar, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)

        # Check if there's any detected text to announce
        if imgchar.strip() != "":
            # Use pyttsx3 to convert text to speech
            try:
                engine.say(imgchar)
                engine.runAndWait()
            except Exception as e:
                print(f"Error in converting text to speech: {e}")

        # Display the frame with text detection
        cv2.imshow('Text Detection Tutorial', frame)

        # Break the loop if 'q' is pressed
        if cv2.waitKey(2) & 0xFF == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
