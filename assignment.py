from abc import ABC, abstractmethod
from datetime import datetime, timedelta
import threading
import time

class Device(ABC):
    def __init__(self, name):
        self._name = name
        self._is_on = False

    @property
    def name(self):
        return self._name

    def turn_on(self):
        self._is_on = True

    def turn_off(self):
        self._is_on = False

    @property
    @abstractmethod
    def status(self):
        pass

    @abstractmethod
    def device_info(self):
        pass

class AdjustableDevice(Device):
    def __init__(self, name, value, min_v, max_v):
        super().__init__(name)
        self._value = value
        self._min = min_v
        self._max = max_v

    def set_value(self, value):
        if self._min <= value <= self._max:
            self._value = value
        else:
            raise ValueError("Value out of range")

class Light(AdjustableDevice):
    def __init__(self, name, brightness=50):
        super().__init__(name, brightness, 0, 100)

    @property
    def status(self):
        return "ON" if self._is_on else "OFF"

    def device_info(self):
        return f"{self.name} (Light) | Brightness: {self._value}% | Status: {self.status}"

class Fan(AdjustableDevice):
    def __init__(self, name, speed=1):
        super().__init__(name, speed, 1, 5)

    @property
    def status(self):
        return "ON" if self._is_on else "OFF"

    def device_info(self):
        return f"{self.name} (Fan) | Speed: {self._value} | Status: {self.status}"

class AC(AdjustableDevice):
    def __init__(self, name, temperature=24):
        super().__init__(name, temperature, 16, 30)

    @property
    def status(self):
        return "ON" if self._is_on else "OFF"

    def device_info(self):
        return f"{self.name} (AC) | Temp: {self._value}°C | Status: {self.status}"

class Camera(Device):
    def __init__(self, name):
        super().__init__(name)
        self._recording = False

    def turn_on(self):
        super().turn_on()
        self._recording = True

    def turn_off(self):
        super().turn_off()
        self._recording = False

    @property
    def status(self):
        return "Recording" if self._recording else "Idle"

    def device_info(self):
        return f"{self.name} (Camera) | {self.status}"

class DoorLock(Device):
    def __init__(self, name):
        super().__init__(name)
        self._locked = True
        self.turn_on()

    def turn_on(self):
        self._locked = True
        self._is_on = True

    def turn_off(self):
        self._locked = False
        self._is_on = False

    @property
    def status(self):
        return "Locked" if self._locked else "Unlocked"

    def device_info(self):
        return f"{self.name} (DoorLock) | {self.status}"

class DeviceFactory:
    _map = {
        "light": Light,
        "fan": Fan,
        "ac": AC,
        "camera": Camera,
        "doorlock": DoorLock
    }

    @staticmethod
    def create(device_type, name):
        device_type = device_type.lower()
        if device_type not in DeviceFactory._map:
            raise ValueError("Invalid device type")
        return DeviceFactory._map[device_type](name)


class Room:
    def __init__(self, name):
        self.name = name
        self.devices = {}

    def add_device(self, device):
        if device.name in self.devices:
            raise ValueError("Device already exists")
        self.devices[device.name] = device

    def get_device(self, name):
        return self.devices.get(name)

    def get_status(self):
        return [d.device_info() for d in self.devices.values()]

class Home:
    def __init__(self):
        self.rooms = {}

    def add_device(self, room_name, device):
        if room_name not in self.rooms:
            self.rooms[room_name] = Room(room_name)
        self.rooms[room_name].add_device(device)

    def get_room(self, room_name):
        return self.rooms.get(room_name)

    def get_status(self, scheduler):
        result = {}
        for r in self.rooms.values():
            result[r.name] = r.get_status()
        result["Scheduled Actions"] = scheduler.get_pending()
        return result

class Scheduler:
    def __init__(self):
        self.tasks = []
        self.lock = threading.Lock()
        self.running = True
        threading.Thread(target=self._run, daemon=True).start()

    def schedule(self, device, action, delay_minutes):
        run_at = datetime.now() + timedelta(minutes=delay_minutes)
        with self.lock:
            self.tasks.append((run_at, device, action))

    def get_pending(self):
        with self.lock:
            if not self.tasks:
                return ["No scheduled actions"]
            return [
                f"{d.name} → {a.__name__} at {t.strftime('%H:%M:%S')}"
                for t, d, a in self.tasks
            ]

    def _run(self):
        while self.running:
            now = datetime.now()
            with self.lock:
                for task in self.tasks[:]:
                    if now >= task[0]:
                        task[2]()
                        self.tasks.remove(task)
            time.sleep(1)

def main():
    home = Home()
    scheduler = Scheduler()

    while True:
        print("\n1. Add Device")
        print("2. Turn Device ON/OFF")
        print("3. Schedule Action")
        print("4. Check Status")
        print("5. Exit")

        choice = input("Choose: ").strip()

        if choice == "1":
            room = input("Room: ")
            dtype = input("Device Type (light/fan/ac/camera/doorlock): ")
            name = input("Device Name: ")
            try:
                device = DeviceFactory.create(dtype, name)
                home.add_device(room, device)
                print("Device added")
            except ValueError as e:
                print(e)

        elif choice in {"2", "3"}:
            room = home.get_room(input("Room: "))
            if not room:
                print("Room not found")
                continue

            device = room.get_device(input("Device Name: "))
            if not device:
                print("Device not found")
                continue

            action = input("ON/OFF: ").lower()
            if action not in {"on", "off"}:
                print("Invalid action")
                continue

            if choice == "2":
                device.turn_on() if action == "on" else device.turn_off()
                print("Action completed")
            else:
                delay = int(input("Delay (minutes): "))
                scheduler.schedule(
                    device,
                    device.turn_on if action == "on" else device.turn_off,
                    delay
                )
                print("Action scheduled")

        elif choice == "4":
            status = home.get_status(scheduler)
            for k, v in status.items():
                print(f"\n{k}:")
                for line in v:
                    print(" ", line)

        elif choice == "5":
            print("Exiting...")
            break

if __name__ == "__main__":
    main()
