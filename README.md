# PulsePoint

### A pulse-monitoring mouse for people who spend long periods working at a computer

![PulsePoint prototype](assets/PulsePoint%20prototype.jpg)


## Project overview

More and more people spend much of their daily lives working, studying, gaming, and communicating through a computer. Long periods of intense work can make it easy to ignore physical warning signs, especially when someone is focused on the screen.

PulsePoint is a prototype that explores how an ordinary computer mouse could become a discreet health-monitoring device. It uses a pulse sensor, an Arduino MKR WiFi 1010, and a Python interface to monitor the user's heart rate while they work.

The aim is not to replace medical equipment. Instead, PulsePoint is designed as an awareness tool: it keeps the user's heart rate visible and provides a clear prompt when the measured value reaches an unusual level.

## How it works

1. The pulse sensor detects changes in blood flow through the user's finger.
2. The Arduino calculates an approximate heart rate in beats per minute (BPM).
3. The reading is transmitted to the computer.
4. A Python program displays the current BPM in a small floating widget at the bottom-right corner of the screen.
5. If the reading is above 120 BPM or below 10 BPM, the interface changes to a full-screen red warning.

```text
Finger
  ↓
Pulse sensor
  ↓
Arduino MKR WiFi 1010
  ↓
Computer / Python program
  ↓
Floating BPM widget
  ↓
Warning screen when the reading is outside the set range
```

## Physical construction

The prototype was built by modifying a wired computer mouse.

![Mouse opened during construction](assets/Mouse%20opened%20during%20construction.jpg)

### 1. Opening the mouse

The mouse was carefully opened so the original circuit board and internal components could be examined. The Arduino was positioned inside the existing mouse shell, alongside the original mouse electronics.

### 2. Installing the Arduino

The Arduino MKR WiFi 1010 was placed inside the mouse case. The Arduino cable was tied together with the original mouse cable so that the prototype remained connected to the computer while the additional wiring stayed organised.

![Arduino installed inside the mouse](assets/Arduino%20installed%20inside%20the%20mouse.jpg)

### 3. Shortening and insulating the sensor cable

The pulse-sensor cable was shortened to reduce excess wiring inside the mouse. The wires were soldered together and covered with heat-shrink tubing to insulate the joints and reduce the risk of accidental short circuits.

![Shortening and insulating the sensor cable](assets/Shortening%20and%20insulating%20the%20sensor%20cable.jpg)

### 4. Positioning the sensor

The pulse sensor was attached to the left-click area of the mouse. Tape was used to hold the sensor in position, and glue was used to help secure the sensor to the mouse shell. This allows the user's finger to rest over the sensor while using the mouse.

![Pulse sensor positioned on the mouse](assets/Pulse%20sensor%20positioned%20on%20the%20mouse.jpg)

### 5. Closing the mouse

After testing the connections, the mouse shell was reassembled. The final prototype keeps the electronics mostly hidden inside the case, while the pulse sensor and its indicator light remain visible on the top surface.

## Software interface

The computer interface was written in Python. It contains two main visual states:

- **Normal state:** a small floating widget shows the current pulse reading in BPM.
- **Warning state:** a large red screen appears when the value is outside the programmed range.

![Normal pulse-reading interface](assets/Normal%20pulse-reading%20interface.png)

The normal interface provides continuous feedback without interrupting the user's work. The widget also indicates when there is no signal, which helps identify when the finger is not positioned correctly on the sensor.

![PulsePoint warning interface](assets/PulsePoint%20warning%20interface.png)

The warning screen displays the measured BPM and asks the user to stop and rest. It also advises the user to call **999** if they experience serious symptoms such as chest pain, dizziness, fainting, or shortness of breath.

## Testing

During testing, the sensor produced readings such as 69–72 BPM in a normal resting condition. A separate test successfully triggered the warning interface at 160 BPM.

The prototype demonstrated the complete interaction between the body, the mouse, the Arduino, and the computer interface:

```text
User's finger → pulse sensor → Arduino → Python → on-screen feedback
```

## Design intention

PulsePoint is based on the idea that health feedback should be integrated into everyday routines rather than requiring a separate medical-looking object. The mouse is already part of the user's working environment, so it provides a familiar and unobtrusive location for the sensor.

The project also questions the boundary between an input device and a wellbeing device. A mouse normally records movement and clicks. PulsePoint adds another layer of interaction by allowing the device to sense the user's physical state and respond through the computer screen.

## Limitations and future development

This prototype is an experimental design project and is not a certified medical device. Pulse sensors can produce inaccurate readings when the finger moves, the sensor is poorly positioned, the cable is disturbed, or the user has cold hands. A single threshold also cannot determine whether a person is in danger.

Future development could include:

- filtering and averaging readings over a longer period;
- detecting whether the sensor has lost contact with the finger;
- adding personal baseline heart-rate settings;
- storing readings to show patterns over time;
- using a wireless connection to reduce cables;
- improving the mouse casing and sensor ergonomics;
- adding an acknowledgement button and escalation options;
- testing the device with more users and different working conditions.

The warning message should not be treated as a diagnosis. Anyone experiencing serious or worrying symptoms should seek appropriate medical help.

## Materials

- Arduino MKR WiFi 1010
- Pulse sensor
- Wired computer mouse
- Connecting wires
- Solder and soldering iron
- Heat-shrink tubing
- Electrical tape and glue
- Computer running Python

## Circuit Diagram

![Circuit Diagram](assets/Circuit%20Diagram.png)

| Pulse sensor | Arduino MKR WiFi 1010 |
|--------------|-----------------------|
| VCC          | 3.3 V (VCC pin)       |
| GND          | GND                   |
| Signal       | A0                    |

**PulsePoint — Making the computer mouse a point of contact between digital work and physical wellbeing.**

## Power Consumption and Battery Feasibility

PulsePoint is powered through the computer’s USB connection, which supplies power to the Arduino MKR WiFi 1010 and transfers sensor data to the computer. No battery is used in the current prototype.

The pulse sensor was measured with a multimeter while operating at 3.3 V. It drew approximately **2.2 mA**. Using Ohm’s law:

$$
V = IR
$$

$$
3.3V = 0.0022A \times 1500\Omega
$$

The sensor’s power consumption was calculated using:

$$
P = IV
$$

$$
P = 0.0022A \times 3.3V = 0.00726W
$$

Therefore, the pulse sensor consumes approximately **7.3 mW**. This measurement applies only to the sensor and excludes the Arduino, mouse electronics and indicator LEDs.

Although a battery-powered version could be developed, the battery would require additional internal space and increase the mouse’s size and weight. This could reduce user comfort and compromise the compact form of the prototype.
