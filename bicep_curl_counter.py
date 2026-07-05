"""
Bicep Curl Rep Counter
-----------------------
A simple real-time exercise tracker built with MediaPipe (pose detection)
and OpenCV (webcam capture + drawing).

How it works:
1. Capture video frames from the webcam using OpenCV.
2. Pass each frame to MediaPipe's Pose model, which detects 33 body
   landmarks (shoulders, elbows, wrists, hips, etc.) as (x, y, z) points.
3. Calculate the angle at the elbow joint using the shoulder, elbow,
   and wrist coordinates (basic geometry / vector math).
4. Track that angle over time:
   - When the arm is straight (~large angle), we're in the "down" stage.
   - When the arm is bent (~small angle), we're in the "up" stage.
   - A rep is counted each time we go from "down" -> "up".
5. Display the live video feed with the rep count and stage overlaid.

Author: <YOUR NAME HERE>
"""

import cv2
import mediapipe as mp
import numpy as np

# ---------------------------------------------------------
# STEP 1: Set up MediaPipe Pose
# ---------------------------------------------------------
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

pose = mp_pose.Pose(
    min_detection_confidence=0.5,  # how confident MediaPipe must be to say "I found a person"
    min_tracking_confidence=0.5    # how confident it must be to keep tracking that person frame-to-frame
)


# ---------------------------------------------------------
# STEP 2: Helper function to calculate the angle at a joint
# ---------------------------------------------------------
def calculate_angle(a, b, c):
    """
    Calculates the angle (in degrees) at point b, formed by points a-b-c.
    Example: a = shoulder, b = elbow, c = wrist -> gives the elbow angle.
    """
    a = np.array(a)  # first point
    b = np.array(b)  # middle point (the joint we're measuring)
    c = np.array(c)  # end point

    # atan2 gives the angle of a vector; we compare the two vectors b->a and b->c
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)

    if angle > 180.0:
        angle = 360 - angle

    return angle


# ---------------------------------------------------------
# STEP 3: Set up webcam capture
# ---------------------------------------------------------
cap = cv2.VideoCapture(0)  # 0 = default webcam

# Rep counter state
counter = 0
stage = None  # will be "up" or "down"

# ---------------------------------------------------------
# STEP 4: Main loop - read frames, detect pose, count reps
# ---------------------------------------------------------
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # MediaPipe expects RGB images, OpenCV gives BGR by default -> convert
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image.flags.writeable = False

    # Run pose detection on this frame
    results = pose.process(image)

    # Convert back to BGR so OpenCV can display it correctly
    image.flags.writeable = True
    image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

    try:
        landmarks = results.pose_landmarks.landmark

        # Get coordinates for the LEFT arm (shoulder, elbow, wrist)
        shoulder = [landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                    landmarks[mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
        elbow = [landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                 landmarks[mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
        wrist = [landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                 landmarks[mp_pose.PoseLandmark.LEFT_WRIST.value].y]

        # Calculate the elbow angle
        angle = calculate_angle(shoulder, elbow, wrist)

        # Display the angle near the elbow on screen
        elbow_pixel = tuple(np.multiply(elbow, [640, 480]).astype(int))
        cv2.putText(image, str(int(angle)), elbow_pixel,
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)

        # Rep counting logic:
        # Arm straight (angle > 160) -> "down" position
        # Arm bent (angle < 30) -> "up" position
        # A rep completes when we go from "down" to "up"
        if angle > 160:
            stage = "down"
        if angle < 30 and stage == "down":
            stage = "up"
            counter += 1
            print(f"Reps: {counter}")

    except Exception:
        # This triggers if no person/landmarks are detected in the frame
        pass

    # ---------------------------------------------------------
    # STEP 5: Draw the UI overlay (rep counter box + skeleton)
    # ---------------------------------------------------------
    cv2.rectangle(image, (0, 0), (250, 80), (245, 117, 16), -1)

    cv2.putText(image, 'REPS', (15, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.putText(image, str(counter), (10, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 2, cv2.LINE_AA)

    cv2.putText(image, 'STAGE', (110, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.putText(image, stage if stage else "-", (100, 65),
                cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 255, 255), 2, cv2.LINE_AA)

    # Draw the pose skeleton (landmarks + connecting lines) on the image
    mp_drawing.draw_landmarks(
        image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
        mp_drawing.DrawingSpec(color=(245, 117, 66), thickness=2, circle_radius=2),
        mp_drawing.DrawingSpec(color=(245, 66, 230), thickness=2, circle_radius=2)
    )

    cv2.imshow('Bicep Curl Counter', image)

    # Press 'q' to quit
    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()