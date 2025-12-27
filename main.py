import cv2
from subprocess import call
import threading

from mediapipe.python.solutions import hands as mpHands, drawing_utils as mpDraw
import time

cap = cv2.VideoCapture(0)

current_time = 0.0
previous_time = 0.0

hands = mpHands.Hands(max_num_hands=2)

gradient_history = []

volume = 0.0
last_volume_int = -1
volume_lock = threading.Lock()

def update_volume_thread():
    """Background thread that updates system volume when it changes"""
    global volume, last_volume_int
    while True:
        with volume_lock:
            volume_int = int(volume)
            if volume_int != last_volume_int:
                call(["osascript", "-e", f"set volume output volume {volume_int}"])
                last_volume_int = volume_int
        time.sleep(0.1)

volume_thread = threading.Thread(target=update_volume_thread, daemon=True)
volume_thread.start()

while True:
    success, img = cap.read()

    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    hand_one = None
    hand_two = None
    hand_one_wrist_x = 0
    hand_one_wrist_y = 0
    hand_two_wrist_x = 0
    hand_two_wrist_y = 0
    previous_gradient = 0.0
    current_gradient = 0.0

    h, w, c = img.shape

    if results.multi_hand_landmarks:
        if len(results.multi_hand_landmarks) >= 1:
            hand_one = results.multi_hand_landmarks[0]
        if len(results.multi_hand_landmarks) >= 2:
            hand_two = results.multi_hand_landmarks[1]

        if hand_one:
            hand_one_wrist_x = int(hand_one.landmark[0].x * w)
            hand_one_wrist_y = int(hand_one.landmark[0].y * h)

        if hand_two:
            hand_two_wrist_x = int(hand_two.landmark[0].x * w)
            hand_two_wrist_y = int(hand_two.landmark[0].y * h)

        if hand_one and hand_two:
            cv2.line(img, (hand_one_wrist_x, hand_one_wrist_y), (hand_two_wrist_x, hand_two_wrist_y), (0, 255, 0), 3)
            
            if hand_two_wrist_x != hand_one_wrist_x:  # Avoid division by zero
                current_gradient = (hand_two_wrist_y - hand_one_wrist_y) / (hand_two_wrist_x - hand_one_wrist_x)

                current_time = time.time()
                
                gradient_history.append((current_time, current_gradient))
                
                gradient_history = [(t, g) for t, g in gradient_history if current_time - t <= .3]
                
                if len(gradient_history) >= 2:                   
                    has_positive = any(g > 0 for _, g in gradient_history)
                    has_negative = any(g < 0 for _, g in gradient_history)
                    
                    if has_positive and has_negative:
                        with volume_lock:
                            volume += 20
                            volume = min(100, max(0, volume))
                        print(f"volume increased to {volume:.1f}\n")




        for handLms in results.multi_hand_landmarks:
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS, mpDraw.DrawingSpec(color=(0, 0, 255), thickness=5, circle_radius=5), mpDraw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2))



    current_time = time.time()
    delta_time = current_time - previous_time
    fps = 1 / delta_time if delta_time > 0 else 0
    

    decay_factor = 0.25 * delta_time
    with volume_lock:
        volume = volume * (1 - decay_factor)
        # Ensure volume doesn't go below 0
        volume = max(0, volume)
    
    previous_time = current_time
    
    cv2.putText(img, str(int(fps)), (10, 120), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 5)
    
    with volume_lock:
        current_volume = volume
    cv2.putText(img, f"volume: {current_volume:.1f}", (10, 220), cv2.FONT_HERSHEY_PLAIN, 5, (255, 255, 0), 3)
    
    cv2.imshow("Image", img)
    cv2.waitKey(1)