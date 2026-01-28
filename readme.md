# Smart Home System (Python)

## About the Project
This project is a simple Smart Home system built in Python to demonstrate Object-Oriented Programming (OOP) concepts. The main focus of this project is clean design, proper use of OOP principles, and writing code that is easy to extend.

The system supports common smart home devices such as lights, fans, ACs, cameras, and door locks. Users can control devices, schedule actions, and check the current status of the home using a menu-driven interface.

---

## Features
- Add different types of devices to rooms
- Turn devices ON or OFF
- Schedule device actions using a time delay (in minutes)
- View the current status of devices and scheduled actions
- Scheduler runs in the background so actions execute on time

---

## OOP Concepts Used

### Encapsulation
Each device manages its own internal state. Device data like power state, brightness, speed, temperature, or lock status is not accessed directly from outside the class. All changes happen through methods and properties.

### Abstraction
A base abstract class `Device` defines the common structure for all devices. Abstract members such as `status` and `device_info()` ensure that every device provides its own implementation.

An additional abstract class `AdjustableDevice` is used for devices that have adjustable values, such as brightness, speed, or temperature.

### Inheritance
Specific devices like `Light`, `Fan`, `AC`, `Camera`, and `DoorLock` inherit from the base classes and reuse shared behavior instead of duplicating code.

### Polymorphism
All devices are controlled using the same interface. The system can turn devices on or off and check their status without knowing the exact device type.

### Composition
The system follows a real-world structure:
- A Home contains multiple Rooms
- Each Room contains multiple Devices
- A Scheduler is used to manage time-based actions

---

## Scheduling Logic
Device actions can be scheduled using a delay in minutes. The scheduler runs in a background thread, which allows scheduled actions to execute even when the program is waiting for user input.

---

## How to Run
1. Make sure Python 3.9 or higher is installed.
2. Save the source code as `smart_home.py`.
3. Run the program using:
   ```bash
   python smart_home.py
