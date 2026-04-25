import requests

# ====== CONFIG ======
HA_URL =  ""         # Replace with your Pi's IP
HA_TOKEN = ""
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