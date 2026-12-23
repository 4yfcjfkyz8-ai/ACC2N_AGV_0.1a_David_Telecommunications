import asyncio
import time
import json
import random
import csv
import os
from datetime import datetime

# =====================================================
# AGV PROJECT: ACC2N_AGV_0.1a
# DEPARTMENT: TELECOMMUNICATIONS ENGINEERING
# =====================================================

# ---------------- SPECIFICATIONS --------------------

WIFI_FREQUENCY = 2.4          # GHz
WIFI_RANGE = 100               # metres, line of sight
WIFI_MAX_DELAY = 0.200         # seconds

LORA_RANGE = 1000              # metres, line of sight

DRIVE_RATE = 20                # Hz
WHEEL_RATE = 50                # Hz
LIDAR_RATE = 10                # Hz
IMU_RATE = 100                 # Hz
TELEMETRY_RATE = 5             # Hz

RADIO_TIMEOUT = 2.0            # seconds

BATTERY_MIN = 21.0             # volts
MAX_TILT = 30.0                # degrees

LIDAR_BAUD = 115200

# ---------------- AGV STATE --------------------------

agv = {
    "time": "",
    "x": 0.0,
    "y": 0.0,
    "heading": 0.0,
    "speed": 0.0,
    "battery_V": 25.9,
    "tilt": 0.0,
    "payload_kg": 0.0,
    "mode": "Manual"
}

wheel_speeds = [0.0] * 6

lidar_readings = {
    "lidar_1": 5.0,
    "lidar_2": 5.0
}

imu_readings = {
    "heading": 0.0,
    "roll": 0.0,
    "pitch": 0.0
}

drive_command = {
    "v": 0.0,
    "w": 0.0
}

last_radio_received = time.perf_counter()

emergency_stop = False
radio_connected = True
system_running = True

# ---------------- PERFORMANCE COUNTERS --------------

stats = {
    "wifi_sent": 0,
    "wifi_received": 0,
    "wifi_lost": 0,
    "lora_sent": 0,
    "lora_received": 0,
    "lora_lost": 0
}


# =====================================================
# WIFI COMMUNICATION
# =====================================================

async def wifi_send(data):

    stats["wifi_sent"] += 1

    # Simulated Wi-Fi transmission delay
    delay = random.uniform(0.020, 0.080)

    await asyncio.sleep(delay)

    if delay < WIFI_MAX_DELAY:

        stats["wifi_received"] += 1

        return {
            "success": True,
            "delay_ms": delay * 1000,
            "data": data
        }

    stats["wifi_lost"] += 1

    return {
        "success": False,
        "delay_ms": delay * 1000
    }


# =====================================================
# LORA COMMUNICATION
# =====================================================

async def lora_send(data):

    global last_radio_received

    stats["lora_sent"] += 1

    # Simulated LoRa transmission
    delay = random.uniform(0.050, 0.150)

    await asyncio.sleep(delay)

    if radio_connected:

        stats["lora_received"] += 1

        last_radio_received = time.perf_counter()

        return {
            "success": True,
            "delay_ms": delay * 1000,
            "data": data
        }

    stats["lora_lost"] += 1

    return {
        "success": False,
        "delay_ms": delay * 1000
    }


# =====================================================
# DRIVE COMMAND - 20 HZ
# =====================================================

async def drive_command_loop():

    global drive_command

    interval = 1 / DRIVE_RATE

    while system_running:

        command = {
            "v": drive_command["v"],
            "w": drive_command["w"]
        }

        result = await wifi_send(command)

        print(
            "[WIFI DRIVE]",
            result["success"],
            "Delay:",
            round(result["delay_ms"], 2),
            "ms"
        )

        await asyncio.sleep(interval)


# =====================================================
# WHEEL SPEED - 50 HZ
# =====================================================

async def wheel_speed_loop():

    global wheel_speeds

    interval = 1 / WHEEL_RATE

    while system_running:

        v = drive_command["v"]

        # Simulated six-wheel speed readings
        wheel_speeds = [
            v * 60,
            v * 60,
            v * 60,
            v * 60,
            v * 60,
            v * 60
        ]

        await asyncio.sleep(interval)


# =====================================================
# LIDAR - 10 HZ
# UART 115200 BAUD
# TWO SENSORS
# RANGE 0.1 TO 12 METRES
# =====================================================

async def lidar_loop():

    global lidar_readings

    interval = 1 / LIDAR_RATE

    while system_running:

        lidar_readings = {
            "lidar_1": round(random.uniform(0.1, 12.0), 2),
            "lidar_2": round(random.uniform(0.1, 12.0), 2)
        }

        await asyncio.sleep(interval)


# =====================================================
# IMU - 100 HZ
# I2C
# =====================================================

async def imu_loop():

    global imu_readings

    interval = 1 / IMU_RATE

    while system_running:

        imu_readings = {
            "heading": agv["heading"],
            "roll": round(random.uniform(-2, 2), 2),
            "pitch": round(random.uniform(-2, 2), 2)
        }

        agv["tilt"] = max(
            abs(imu_readings["roll"]),
            abs(imu_readings["pitch"])
        )

        await asyncio.sleep(interval)


# =====================================================
# TELEMETRY - 5 HZ
# JSON FORMAT
# =====================================================

async def telemetry_loop():

    interval = 1 / TELEMETRY_RATE

    while system_running:

        agv["time"] = datetime.now().isoformat()

        telemetry_packet = {
            "time": agv["time"],
            "x": agv["x"],
            "y": agv["y"],
            "heading": agv["heading"],
            "speed": agv["speed"],
            "battery_V": agv["battery_V"],
            "tilt": agv["tilt"],
            "payload_kg": agv["payload_kg"],
            "mode": agv["mode"]
        }

        packet = json.dumps(telemetry_packet)

        result = await lora_send(packet)

        print("\n[LORA TELEMETRY]")
        print(packet)
        print("Delivery:", result["success"])

        await asyncio.sleep(interval)


# =====================================================
# SAFETY SYSTEM
# =====================================================

async def safety_loop():

    global system_running

    while system_running:

        radio_lost = (
            time.perf_counter() - last_radio_received
            > RADIO_TIMEOUT
        )

        if emergency_stop:

            print("EMERGENCY STOP ACTIVATED")

        elif radio_lost:

            print("RADIO LINK LOST - SAFE STOP")

        elif agv["battery_V"] < BATTERY_MIN:

            print("LOW BATTERY - SAFE STOP")

        elif agv["tilt"] > MAX_TILT:

            print("EXCESSIVE TILT - SAFE STOP")

        else:

            await asyncio.sleep(0.01)
            continue

        drive_command["v"] = 0.0
        drive_command["w"] = 0.0
        agv["speed"] = 0.0
        agv["mode"] = "Emergency Stop"

        await asyncio.sleep(0.1)


# =====================================================
# ARENA MAP
# CSV GRID 16 X 12
# 0 = FREE
# 1 = OBSTACLE
# CELL SIZE = 0.5 METRES
# =====================================================

def create_arena_map():

    grid = [[0 for _ in range(16)] for _ in range(12)]

    # Example obstacles
    grid[3][4] = 1
    grid[5][8] = 1
    grid[7][10] = 1

    with open("arena_map.csv", "w", newline="") as file:

        writer = csv.writer(file)
        writer.writerows(grid)

    print("Arena map exported: arena_map.csv")


# =====================================================
# DASHBOARD
# =====================================================

async def dashboard_loop():

    while system_running:

        os.system("cls" if os.name == "nt" else "clear")

        print("======================================")
        print("       ACC2N AGV TELECOM DASHBOARD")
        print("======================================")

        print("Wi-Fi frequency:", WIFI_FREQUENCY, "GHz")
        print("Wi-Fi range:", WIFI_RANGE, "m")
        print("LoRa range:", LORA_RANGE, "m")

        print("\nREFRESH RATES")
        print("Drive commands:", DRIVE_RATE, "Hz")
        print("Wheel speeds:", WHEEL_RATE, "Hz")
        print("LIDAR:", LIDAR_RATE, "Hz")
        print("IMU:", IMU_RATE, "Hz")
        print("Telemetry:", TELEMETRY_RATE, "Hz")

        print("\nAGV TELEMETRY")
        print(json.dumps(agv, indent=4))

        print("\nWHEEL SPEEDS")
        print(wheel_speeds)

        print("\nLIDAR")
        print(lidar_readings)

        print("\nIMU")
        print(imu_readings)

        print("\nCOMMUNICATION STATISTICS")
        print(stats)

        await asyncio.sleep(0.5)


# =====================================================
# MAIN SYSTEM
# =====================================================

async def main():

    create_arena_map()

    print("AGV TELECOMMUNICATION SYSTEM STARTING")

    tasks = [
        drive_command_loop(),
        wheel_speed_loop(),
        lidar_loop(),
        imu_loop(),
        telemetry_loop(),
        safety_loop(),
        dashboard_loop()
    ]

    await asyncio.gather(*tasks)


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:

        print("\nAGV TELECOMMUNICATION SYSTEM STOPPED")