import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
import cv2
import time
from threading import Thread
from collections import deque
import urllib.request
import os
import math

class KalmanFilter2D:
    """2D Kalman Filter for face tracking."""
    
    def __init__(self, dt=1.0, process_noise=5, measurement_noise=50.0, ema_alpha=0.5):
        """Initialize 2D Kalman Filter."""
        self.dt = dt
        self.ema_alpha = ema_alpha
        self.ema_state = None
        
        # State vector [x, y, vx, vy]
        self.x = np.zeros(4)
        
        # State transition matrix
        self.A = np.array([
            [1, 0, dt, 0],
            [0, 1, 0, dt],
            [0, 0, 1, 0],
            [0, 0, 0, 1]
        ])
        
        # Measurement matrix
        self.H = np.array([
            [1, 0, 0, 0],
            [0, 1, 0, 0]
        ])
        
        # Process noise covariance
        q = process_noise ** 10
        self.Q = q * np.array([
            [dt**4/4, 0, dt**3/2, 0],
            [0, dt**4/4, 0, dt**3/2],
            [dt**3/2, 0, dt**2, 0],
            [0, dt**3/2, 0, dt**2]
        ])
        
        # Measurement noise covariance
        r = measurement_noise ** 30
        self.R = r * np.eye(2)
        
        # Estimate covariance
        self.P = np.eye(4) * 1000
    def predict(self, velocity_measurement):
        # Update velocity in state with measurement
        self.x[2:4] = self.ema_alpha * velocity_measurement + (1 - self.ema_alpha) * self.x[2:4]
        velocityerror = np.linalg.norm(velocity_measurement - self.x[2:4])
        # Integrate position explicitly using x(t+1) = x(t) + vx(t) * dt
        dt = self.dt
        self.x[0:2] = self.x[0:2] + self.x[2:4] * dt

        # Predict covariance (using state transition A)
        self.P = self.A @ self.P @ self.A.T + self.Q
        return velocityerror, self.x.copy()
    
    def update(self, position_measurement):
        # Innovation (measurement residual)
        y = position_measurement - self.H @ self.x
        
        # Innovation covariance
        S = self.H @ self.P @ self.H.T + self.R
        
        # Kalman gain
        K = self.P @ self.H.T @ np.linalg.inv(S)
        
        # Update state estimate
        position_measurementerror = np.linalg.norm(position_measurement - self.x[0:2])
        self.x = self.x + K @ y
        
        # Update covariance estimate
        I = np.eye(len(self.x))
        self.P = (I - K @ self.H) @ self.P
        
        # Apply EMA filter if enabled
        if self.ema_alpha is not None:
            if self.ema_state is None:
                self.ema_state = self.x.copy()
            else:
                self.ema_state = 0.3 * self.x + (1 - 0.3) * self.ema_state
            return self.ema_state.copy(), K
        
        return position_measurementerror, self.x.copy(), K   
def run_2d_kalman_filter_demo(n_steps=200, use_ema=True, ema_alpha=0.3, pos_measured=None, vel_measured=None):
    # Initialize Kalman filter
    dt = 0.1
    kf = KalmanFilter2D(
        dt=dt,
        process_noise=0.1,
        measurement_noise=1.0,
        ema_alpha=ema_alpha if use_ema else None
    )
    
    
    # Storage for results
    true_states = []
    position_measurements = []
    velocity_measurements = []
    estimates = []
    predictions = []
    position_covs = []
    
    # Run simulation
    for t in range(n_steps):
        # Generate true state
        # PREDICT step - uses VELOCITY measurement as input
        position_errors,predicted = kf.predict(vel_measured)
        
        # UPDATE step - uses POSITION measurement as input
        estimate, K = kf.update(pos_measured)
        
        # Store results
        position_measurements.append(pos_measured)
        velocity_measurements.append(vel_measured)
        estimates.append(estimate)
        predictions.append(predicted)
    
    # Convert to numpy arrays
    position_measurements = np.array(position_measurements)
    velocity_measurements = np.array(velocity_measurements)
    estimates = np.array(estimates)
    predictions = np.array(predictions)
    
    # Calculate errors
    return {
        #'time': time,
        'true_states': true_states,
        'position_measurements': position_measurements,
        'velocity_measurements': velocity_measurements,
        'estimates': estimates,
        'predictions': predictions
    }


if __name__ == "__main__":
    # Run the demo
    print("2D Kalman Filter Demo")
    print("=" * 50)
    print("PREDICT step: Uses velocity measurements")
    print("UPDATE step:  Uses position measurements")
    print("EMA Filter:   Smooths oscillations in output")
    print("=" * 50)
    previous_x = 0
    previous_y = 0
    # Run with EMA filter enabled (adjust ema_alpha to control smoothing)
    # ema_alpha: 0.1 = very smooth (laggy), 0.5 = balanced, 0.9 = responsive (less smooth)
    frame_count = 0

class ThreadedCamera:
    def __init__(self, src=0, width=640, height=480):
        self.cap = cv2.VideoCapture(src, cv2.CAP_DSHOW)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, 60)
        self.ret, self.frame = self.cap.read()
        self.running = True
        self.thread = Thread(target=self._update, daemon=True)
        self.thread.start()
    
    def _update(self):
        while self.running:
            if self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    self.ret = ret
                    self.frame = frame
            time.sleep(0.01)
    
    def read(self):
        return self.ret, self.frame
    
    def stop(self):
        self.running = False
        self.thread.join()
        self.cap.release()


# Download model function
def download_yunet_model():
    import urllib.request
    import os
    
    model_file = "face_detection_yunet_2023mar.onnx"
    
    if os.path.exists(model_file):
        print(f"✓ Model file found: {model_file}")
        return model_file
    
    print("Downloading YuNet model (this only happens once)...")
    url = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
    
    try:
        urllib.request.urlretrieve(url, model_file)
        print("✓ Model downloaded successfully!")
        return model_file
    except Exception as e:
        print(f"✗ Download failed: {e}")
        print("\nPlease download manually:")
        print(f"1. Go to: {url}")
        print(f"2. Save as: {model_file}")
        print("3. Place in same folder as this script")
        return None


# Download and load model
model_file = download_yunet_model()

if model_file is None:
    print("\n⚠ Cannot proceed without model file")
    exit()

print("\nInitializing YuNet detector...")
try:
    # Create YuNet face detector
    detector = cv2.FaceDetectorYN_create(
        model=model_file,
        config="",
        input_size=(320, 320),
        score_threshold=0.6,
        nms_threshold=0.3,
        top_k=5000
    )
    print("✓ YuNet detector ready!\n")
except Exception as e:
    print(f"✗ Error loading detector: {e}")
    print("\nMake sure you have OpenCV 4.5.4 or newer:")
    print("pip install --upgrade opencv-python")
    exit()
def map_range_np(arr, in_min, in_max, out_min, out_max, clamp=True):
    arr = np.asarray(arr, dtype=float)
    if in_max == in_min:
        result = np.full_like(arr, float(out_min))
    else:
        result = (arr - in_min) * (out_max - out_min) / (in_max - in_min) + out_min
    if clamp:
        lo, hi = (out_min, out_max) if out_min <= out_max else (out_max, out_min)
        result = np.clip(result, lo, hi)
    return result
def calculate_required_acceleration(x, y, vx, vy):
    # --- 1. DEFINE GAINS (Tuning Constants) ---
    # Kp (Proportional Gain): Drives acceleration based on position error.
    # Higher Kp = faster response, but can cause overshoot/instability.
    KP = 1.5 
    
    # KD (Derivative Gain): Drives acceleration based on velocity error.
    # Higher KD = more damping, less oscillation.
    KD = 0.8
    
    # --- 2. DEFINE TARGETS ---
    # The reference point you are trying to reach.
    x_ref, y_ref = 10.0, 5.0 
    
    # The velocity you want to have when you reach the target (e.g., stop at target).
    vx_ref, vy_ref = 0.0, 0.0

    # --- 3. CALCULATE ERRORS ---
    # Position Error
    error_x = x_ref - x
    error_y = y_ref - y
    
    # Velocity Error
    error_vx = vx_ref - vx
    error_vy = vy_ref - vy

    # --- 4. CALCULATE ACCELERATION (Control Input) ---
    # a = Kp * (Position Error) + Kd * (Velocity Error)
    
    # Acceleration in X-direction
    ax = KP * error_x + KD * error_vx
    
    # Acceleration in Y-direction
    ay = KP * error_y + KD * error_vy

    return ax, ay
def round_to_sf(x, n_sf=2):
    """
    Rounds a number x to n_sf significant figures. Defaults to 2 SF.
    """
    if x == 0:
        return 0.0
    magnitude = math.floor(math.log10(abs(x)))
    p = n_sf - 1 - magnitude
    
    # 3. Use Python's built-in round() with the calculated decimal place
    return round(x, p)
# Initialize camera
camera = ThreadedCamera(0, width=640, height=480)

# Variables for tracking
position_buffer_x = deque(maxlen=5)
position_buffer_y = deque(maxlen=5)
previous_x = 0
previous_y = 0
faces = []
velocity_x = 0
velocity_y = 0
last_valid_faces = []
no_face_counter = 0
emavelocity = 0
last_velocity_time = time.time()
VELOCITY_DELAY = 0.05
frame_count = 0

# Velocity filtering parameters
VELOCITY_EMA_ALPHA = 0.6  # Lower = more smoothing (0-1) | Higher = more responsive

# Create window
window_name = 'YuNet Face Detection'
cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

print("Controls:")
print("  'q' - Quit")
print("\nDetecting faces...\n")

while True:
    ret, frame = camera.read()
    
    if not ret or frame is None:
        continue
    
    frame_count += 1
    current_time = time.time()
    
    # Detect faces with YuNet (every 2nd frame)
    if frame_count % 2 == 0:
        h, w = frame.shape[:2]
        detector.setInputSize((w, h))
        
        _, detections = detector.detect(frame)
        
        detected_faces = []
        confidences = []
        
        if detections is not None:
            for face in detections:
                x, y, w, h = int(face[0]), int(face[1]), int(face[2]), int(face[3])
                confidence = face[-1]
                
                if confidence > 0.6:
                    detected_faces.append((x, y, w, h))
                    confidences.append(confidence)
        
        # Temporal smoothing
        if len(detected_faces) > 0:
            faces = detected_faces
            last_valid_faces = detected_faces
            no_face_counter = 0
        else:
            no_face_counter += 1
            if no_face_counter < 10:
                faces = last_valid_faces
            else:
                faces = []
    
    # Draw faces and calculate velocity
    for idx, (x, y, w, h) in enumerate(faces):
        # Calculate center of face
        center_x = x + w // 2
        center_y = y + h // 2
        
        # Get confidence
        conf_text = ""
        if frame_count % 2 == 0 and idx < len(confidences):
            conf_text = f" {confidences[idx]:.2f}"
        
        # Draw rectangle
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        cv2.putText(frame, f'Face{conf_text}', (x, y-10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        # Calculate velocity and predicted center
        if frame_count % 2 == 0:
            time_elapsed = current_time - last_velocity_time
            # Calculate velocity components (pixels per second)
            center_x = x + w // 2
            center_y = y + h // 2
            velocity_x = round(np.clip(velocity_x, 20, 5000), 1)
            velocity_y = round(np.clip(velocity_y, 20, 5000), 1)
            previousvx = 0
            previousvy = 0
            time.sleep(0.05)
            velocity_x = (center_x - previousvx) / 0.1
            velocity_y = (center_y - previousvy) / 0.1
            previousvx = center_x
            previousvy = center_y
            smoothedprevx = 0
            smoothedprevy = 0
            # Predicted position using integration: x(t+1) = x(t) + vx * dt
            ax, ay = calculate_required_acceleration(center_x, center_y, velocity_x, velocity_y)
            dt = 0.005
            damping = 0.70  # Faces naturally slow down
            predicted_x = center_x + (velocity_x * damping * dt) + (0.5 * ax * dt**2)
            predicted_y = center_y + (velocity_y * damping * dt) + (0.5 * ay * dt**2)
           
            """
            errorx = round(abs(predicted_x-x),1)
            errory = round(abs(predicted_y-y),1)
            emalphax = round_to_sf(map_range_np(errorx,1,150,0, 0.7))
            emalphay = round_to_sf(map_range_np(errory,1,150,0, 0.7))
            smoothedprevx = emalphax * predicted_x + (1 - emalphax) * smoothedprevx
            smoothedprevy = emalphay * predicted_y + (1 - emalphay) * smoothedprevy
            print("Smoothing applied:",smoothedprevx,smoothedprevy,predicted_x,predicted_y)
            # Update tracking using measured center for next diff
           """
            
    # Display info
            resultsc = run_2d_kalman_filter_demo(
                n_steps=1,
                use_ema=True,
                ema_alpha=VELOCITY_EMA_ALPHA,
                pos_measured=np.array([predicted_x,predicted_y]),
                vel_measured=np.array([velocity_x, velocity_y])
                                )
            cv2.putText(frame, f'Faces: {len(faces)}', (10, 30), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            print(velocity_x,velocity_y)
            cv2.putText(frame, f'Velocity: {emavelocity:.1f}', (10, 70), 
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            estimate = resultsc['estimates'][0]
            estimated_x = estimate[0]
            estimated_y = estimate[1]
            estimated_vx = estimate[2]
            estimated_vy = estimate[3]
            cv2.circle(frame, (int(estimated_x), int(estimated_y)), 30, (0, 255, 0), 2)
            cv2.imshow(window_name, frame)

    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
camera.stop()
cv2.destroyAllWindows()
print("\n✓ Done!")