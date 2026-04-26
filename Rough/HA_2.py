import os
import math
import time

import cv2
import mediapipe as mp
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Home Assistant credentials ---
HA_URL = os.getenv('HA_URL')           # e.g. http://[2406:7400:...]:8123 or http://192.168.0.102:8123
HA_TOKEN = os.getenv('HA_TOKEN')       # Long-Lived Access Token
ENTITY_ID = os.getenv('ENTITY_ID', 'light.smart_bulb_12_5w')

# --- Pinch detection settings ---
PINCH_THRESHOLD = float(os.getenv('PINCH_THRESHOLD', '0.06'))
PINCH_COOLDOWN = float(os.getenv('PINCH_COOLDOWN', '2.0'))
CAMERA_INDEX = int(os.getenv('CAMERA_INDEX', '0'))

# Headers for Home Assistant API
HEADERS = {
    "Authorization": f"Bearer {HA_TOKEN}",
    "Content-Type": "application/json",
} 


def check_bulb_status():
    """Return True if bulb is on, False if off or error."""
    try:
        url = f"{HA_URL}/api/states/{ENTITY_ID}"
        response = requests.get(url, headers=HEADERS, timeout=3)
        if response.status_code == 200:
            state = response.json().get("state")
            return state == "on"
        else:
            print(f"Status check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"Error checking status: {e}")
        return False


def turn_on():
    try:
        url = f"{HA_URL}/api/services/light/turn_on"
        data = {"entity_id": ENTITY_ID}
        r = requests.post(url, headers=HEADERS, json=data, timeout=3)
        if r.status_code == 200:
            print("💡 Bulb ON")
        else:
            print(f"Turn on failed: {r.status_code}")
    except Exception as e:
        print(f"Error turning on: {e}")


def turn_off():
    try:
        url = f"{HA_URL}/api/services/light/turn_off"
        data = {"entity_id": ENTITY_ID}
        r = requests.post(url, headers=HEADERS, json=data, timeout=3)
        if r.status_code == 200:
            print("🌑 Bulb OFF")
        else:
            print(f"Turn off failed: {r.status_code}")
    except Exception as e:
        print(f"Error turning off: {e}")


def toggle_bulb():
    """Turn bulb on if off, off if on."""
    if check_bulb_status():
        print("Toggling OFF")
        turn_off()
    else:
        print("Toggling ON")
        turn_on()


def _dist(a, b):
    return math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)


def detect_pinch(hand_landmarks) -> bool:
    """
    Return True if thumb tip (4) and index tip (8) are close enough (pinch).
    """
    if hand_landmarks is None:
        return False
    lm = hand_landmarks.landmark
    if len(lm) < 9:
        return False
    d = _dist(lm[4], lm[8])
    return d <= PINCH_THRESHOLD


def main():
    # Quick connection test
    print("Testing Home Assistant connection...")
    initial_status = check_bulb_status()
    print(f"Bulb is currently: {'ON' if initial_status else 'OFF'}\n")

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.5,
    )

    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        print("Cannot open camera. Check CAMERA_INDEX.")
        return

    last_toggle_time = 0.0
    last_status_time = 0.0
    cached_status = initial_status
    print("Pinch (thumb + index) to toggle bulb. Press 'q' to quit.")

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        pinch = False
        if results.multi_hand_landmarks:
            for hlm in results.multi_hand_landmarks:
                if detect_pinch(hlm):
                    pinch = True
                    break

        now = time.time()
        if pinch and (now - last_toggle_time) >= PINCH_COOLDOWN:
            toggle_bulb()
            last_toggle_time = now
            cached_status = check_bulb_status()
            last_status_time = now
        elif (now - last_status_time) > 1.0:   # poll every 1s instead of 0.5s to reduce HA load
            cached_status = check_bulb_status()
            last_status_time = now

        status = "ON" if cached_status else "OFF"
        cv2.putText(
            frame, f"Bulb: {status} | Pinch to toggle",
            (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2
        )
        if pinch:
            cv2.putText(frame, "PINCH!", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        cv2.imshow("Pinch to toggle bulb (HA)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    hands.close()


if __name__ == "__main__":
    main()