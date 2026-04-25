import requests

# ====== CONFIG ======
HA_URL =  "http://[2406:7400:111:6562:ebf5:1dfa:8ef5:1797]:8123"         # Replace with your Pi's IP
HA_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiIzOGIyYzQ3M2UxMmE0Y2U2ODY2ZTUzMWM2YjM5MDg4YSIsImlhdCI6MTc3NzAzNTY4MiwiZXhwIjoyMDkyMzk1NjgyfQ.B-BwGAY0WtEoe547UQgZ9pSImmSU_tAfHIewZpuXUqk"                    # Replace with your Long-Lived Token
ENTITY_ID = "light.smart_bulb_12_5w"         # Replace with your bulb's entity ID
# ====================

HEADERS = {
    "Authorization": f"Bearer {HA_TOKEN}",
    "Content-Type": "application/json",
}


def turn_on():
    url = f"{HA_URL}/api/services/light/turn_on"
    data = {"entity_id": ENTITY_ID}
    response = requests.post(url, headers=HEADERS, json=data)
    if response.status_code == 200:
        print("💡 Bulb turned ON")
    else:
        print(f"❌ Failed: {response.status_code} — {response.text}")


def turn_off():
    url = f"{HA_URL}/api/services/light/turn_off"
    data = {"entity_id": ENTITY_ID}
    response = requests.post(url, headers=HEADERS, json=data)
    if response.status_code == 200:
        print("🌑 Bulb turned OFF")
    else:
        print(f"❌ Failed: {response.status_code} — {response.text}")


def get_state():
    url = f"{HA_URL}/api/states/{ENTITY_ID}"
    response = requests.get(url, headers=HEADERS)
    if response.status_code == 200:
        state = response.json().get("state")
        print(f"🔍 Bulb is currently: {state.upper()}")
        return state
    else:
        print(f"❌ Failed to get state: {response.status_code}")
        return None


def toggle():
    """Smart toggle — checks current state and flips it."""
    state = get_state()
    if state == "on":
        turn_off()
    elif state == "off":
        turn_on()


# ====== TEST ======
if __name__ == "__main__":
    print("Testing Home Assistant connection...\n")

    get_state()
    turn_on()
    input("Press Enter to turn OFF...")
    turn_off()