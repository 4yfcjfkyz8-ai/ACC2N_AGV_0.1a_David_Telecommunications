from communication.wifi import WiFiLink
from communication.lora import LoRaLink
from vehicle.controller import VehicleController
from vehicle.telemetry import make_telemetry
from vehicle.camera import CameraGimbal
from dashboard.app import show_dashboard
def run_integrated_agv():
    # Initialize communication systems
    wifi = WiFiLink(seed=21)
    lora = LoRaLink(seed=22)
    # Initialize AGV components
    vehicle = VehicleController()
    camera = CameraGimbal()
    print("\n====================================")
    print("       AGV TELECOMMUNICATIONS")
    print("====================================")
    print("[ONLINE] Wi-Fi communication")
    print("[ONLINE] LoRa communication")
    print("[ONLINE] Vehicle controller")
    print("[ONLINE] Pan-and-tilt camera")
    print("\nCOMMAND FORMAT:")
    print("throttle,steering,pan,tilt")
    print("\nExample: 0.5,0.0,90,20")
    print("Enter q to stop the AGV and exit.")
    while True:
        command = input("\nAGV COMMAND: ").strip()
        if command.lower() == "q":
            vehicle.stop()
            print("\n[SHUTDOWN] AGV stopped.")
            print("[SHUTDOWN] System terminated.")
            break
        try:
            throttle, steering, pan, tilt = map(
                float,
                command.split(",")
            )
            # Generate movement command
            drive_command = vehicle.command(
                throttle,
                steering
            )
            # Generate camera positioning command
            camera_command = camera.aim(
                pan,
                tilt
            )
            # Send movement command through Wi-Fi
            drive_result = wifi.transmit(
                drive_command,
                distance_m=50
            )
            # Send camera command through Wi-Fi
            camera_result = wifi.transmit(
                camera_command,
                distance_m=50
            )
            print("\n========== WI-FI STATUS ==========")
            print(
                "Drive command:",
                "DELIVERED" if drive_result["delivered"]
                else "LOST"
            )
            print(
                "Camera command:",
                "DELIVERED" if camera_result["delivered"]
                else "LOST"
            )
            # Generate AGV telemetry
            telemetry = make_telemetry(
                vehicle,
                camera
            )
            # Transmit telemetry through LoRa
            telemetry_result = lora.transmit(
                telemetry,
                distance_m=500
            )
            print("\n========== LORA STATUS ==========")
            print(
                "Telemetry:",
                "DELIVERED" if telemetry_result["delivered"]
                else "LOST"
            )
            # Display received telemetry
            if telemetry_result["delivered"]:
                print("\n========== AGV DASHBOARD ==========")
                show_dashboard(
                    telemetry_result["payload"]
                )
        except ValueError:
            print("\n[ERROR] Invalid command.")
            print("Use this format: 0.5,0.0,90,20")
def main():
    run_integrated_agv()
if __name__ == "__main__":
    main()