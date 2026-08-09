import time
import random
import threading
import collections

# 1. Service Simulation: Represents a component that can be healthy or fail.
class Service:
    def __init__(self, name):
        self.name = name
        self.status = "RUNNING"
        self.failure_count = 0
        self.last_status_change = time.time()

    def health_check(self):
        """Simulates a health check for the service."""
        return self.status == "RUNNING"

    def fail(self):
        """Changes the service status to FAILED."""
        if self.status == "RUNNING":
            self.status = "FAILED"
            self.failure_count += 1
            self.last_status_change = time.time()
            print(f"[{time.strftime('%H:%M:%S')}] SERVICE '{self.name}' FAILED! (Total failures: {self.failure_count})")

    def restart(self):
        """Attempts to restart the service, changing its status to RUNNING."""
        if self.status == "FAILED":
            self.status = "RUNNING"
            self.last_status_change = time.time()
            print(f"[{time.strftime('%H:%M:%S')}] SERVICE '{self.name}' RESTARTED!")

# 2. Telemetry System: Gathers and logs events for monitoring and analysis.
class Telemetry:
    def __init__(self):
        self.events = collections.deque(maxlen=100) # Store recent events

    def log_event(self, event_type, message):
        timestamp = time.time()
        self.events.append((timestamp, event_type, message))

# 3. Chaos Engineering Component: Periodically injects failures into the system.
class ChaosInjector(threading.Thread):
    def __init__(self, service, telemetry, chaos_probability=0.3, interval=2):
        super().__init__()
        self.service = service
        self.telemetry = telemetry
        self.chaos_probability = chaos_probability
        self.interval = interval
        self._running = True

    def run(self):
        while self._running:
            time.sleep(self.interval)
            if random.random() < self.chaos_probability:
                # --- CHAOS ENGINEERING: Introduce a fault --- 
                self.service.fail()
                self.telemetry.log_event("CHAOS", f"Injected failure into '{self.service.name}'")

    def stop(self):
        self._running = False

# 4. Monitoring Component: Continuously checks the health of services.
class Monitor(threading.Thread):
    def __init__(self, service, telemetry, check_interval=1):
        super().__init__()
        self.service = service
        self.telemetry = telemetry
        self.check_interval = check_interval
        self._running = True

    def run(self):
        while self._running:
            time.sleep(self.check_interval)
            if not self.service.health_check():
                # --- MONITORING: Detects a service failure --- 
                self.telemetry.log_event("MONITOR", f"Detected '{self.service.name}' is FAILED")
            else:
                self.telemetry.log_event("MONITOR", f"'{self.service.name}' is RUNNING")

    def stop(self):
        self._running = False

# 5. Self-Healing Component: Automatically takes action to recover from detected failures.
class SelfHealingAgent(threading.Thread):
    def __init__(self, service, telemetry, healing_interval=1.5):
        super().__init__()
        self.service = service
        self.telemetry = telemetry
        self.healing_interval = healing_interval
        self._running = True

    def run(self):
        while self._running:
            time.sleep(self.healing_interval)
            if not self.service.health_check():
                # --- SELF-HEALING: Attempts to recover the service --- 
                print(f"[{time.strftime('%H:%M:%S')}] SELF-HEALING: Attempting to restart '{self.service.name}'...")
                self.service.restart()
                self.telemetry.log_event("HEALING", f"Attempted restart for '{self.service.name}'")

    def stop(self):
        self._running = False

# Main simulation orchestration
def main():
    print("--- ChronicleOps Simulation: Autonomous Chaos Engineering & Self-Healing ---")
    print("Simulating a service, chaos injection, monitoring, and self-healing.")
    print("Press Ctrl+C to stop.\n")

    # Initialize components
    my_service = Service("WebApp-Service-01")
    telemetry_system = Telemetry()

    # Start threads for each component
    chaos_injector = ChaosInjector(my_service, telemetry_system, chaos_probability=0.4, interval=3)
    monitor = Monitor(my_service, telemetry_system, check_interval=1)
    self_healing_agent = SelfHealingAgent(my_service, telemetry_system, healing_interval=2)

    chaos_injector.start()
    monitor.start()
    self_healing_agent.start()

    try:
        # Run the simulation for a duration (e.g., 30 seconds) or until interrupted
        for _ in range(15): # Loop 15 times, with 2 seconds sleep per loop = 30 seconds total
            time.sleep(2)

    except KeyboardInterrupt:
        print("\nStopping simulation...")
    finally:
        # Stop all threads gracefully
        chaos_injector.stop()
        monitor.stop()
        self_healing_agent.stop()

        chaos_injector.join()
        monitor.join()
        self_healing_agent.join()
        print("Simulation stopped.")
        print(f"Total failures for '{my_service.name}': {my_service.failure_count}")

if __name__ == "__main__":
    main()
