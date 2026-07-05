Bicep Curl Rep Counter

A real-time exercise rep counter built with MediaPipe (pose detection) and OpenCV (video capture + rendering). The app uses your webcam to track body landmarks, calculates the elbow joint angle, and automatically counts bicep curl repetitions as you perform them.

Demo

The app opens your webcam feed with:


A live skeleton overlay showing detected body landmarks
A real-time rep counter
Current stage indicator ("up" / "down")


How It Works


Capture — OpenCV reads live frames from the webcam.
Pose Detection — Each frame is passed to MediaPipe's Pose model, which detects 33 body landmarks (shoulders, elbows, wrists, hips, etc.) as (x, y, z) coordinates.
Angle Calculation — Using the shoulder, elbow, and wrist coordinates, the elbow angle is calculated with basic vector math (arctan2).
Rep Logic — The app tracks the angle across frames:

Angle > 160° → arm is straight → "down" stage
Angle < 30° while in "down" stage → arm is bent → "up" stage → rep counted



Display — OpenCV renders the skeleton, rep count, and stage directly onto the video feed in real time.


Tech Stack


Python 3.11
MediaPipe 0.10.14 — pose landmark detection
OpenCV — video capture and drawing
NumPy — angle/vector calculations<img width="1482" height="762" alt="Screenshot 2026-07-05 174310" src="https://github.com/user-attachments/assets/fac52851-09ae-4828-b8db-f5869857eda2" />
