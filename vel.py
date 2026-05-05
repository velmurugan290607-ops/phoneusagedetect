import cv2
import time
import os
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

start_time = None
total_time = 0
alarm_triggered = False

# Mac system beep sound file
ALARM_SOUND = "/System/Library/Sounds/Glass.aiff"

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)

    phone = False
    person = False

    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            label = model.names[cls]

            if "cell phone" in label:
                phone = True
            elif "person" in label:
                person = True

    # start/stop timer
    if phone and person:
        if start_time is None:
            start_time = time.time()
    else:
        if start_time is not None:
            total_time += time.time() - start_time
            start_time = None

    current_time = total_time
    if start_time is not None:
        current_time += time.time() - start_time

    # 🔥 ALARM FEATURE (30 sec rule)
    if current_time > 30 and not alarm_triggered:
        print("⚠️ WARNING: Phone usage exceeded 30 seconds!")
        os.system(f"afplay {ALARM_SOUND}")
        alarm_triggered = True

    # reset alarm if user stops using phone
    if current_time < 5:
        alarm_triggered = False

    # UI display
    cv2.putText(frame, f"Time: {int(current_time)} sec",
                (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 255, 0), 2)

    cv2.imshow("Phone Tracker Alarm System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

print(f"\nTotal phone usage: {int(current_time)} seconds")