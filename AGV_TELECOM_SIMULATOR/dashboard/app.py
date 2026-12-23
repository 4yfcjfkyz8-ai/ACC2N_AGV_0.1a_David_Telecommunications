import json

def show_dashboard(telemetry):
    print("\n--- AGV TELEMETRY DASHBOARD ---")
    print(json.dumps(telemetry, indent=2))
