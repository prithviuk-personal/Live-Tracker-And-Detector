# 🥁 LiveTrackerAndDetector

A high-performance, real-time rhythm analysis engine designed for drummers and musicians. This tool tracks performance accuracy against a target BPM using either **MIDI hardware** (like the Korg MPS-10) or **Acoustic Input** (microphone).

---

## 🚀 Key Features

* **Dual-Input Engine:** Seamlessly toggle between MIDI pads and Microphone-based transient detection.
* **Millisecond Accuracy:** Measures timing drift down to the millisecond (ms) to show if you are rushing (**Early**) or dragging (**Late**).
* **Intelligent Detect Mode:** Features a "Tap Tempo" engine that calculates your BPM across 5 hits and locks the tracking grid instantly.
* **Subdivision Support:** Switch between **1/4**, **1/8**, and **1/16** note grids on the fly.
* **Visual Dashboards:**
    * **Needle View:** A tuner-style visualizer for instant feedback.
    * **Timeline View:** A scrolling history graph to see your consistency over time.
* **Integrated Metronome:** Sample-accurate synthesized audio click track synced to the engine.
* **Web GUI:** Built-in Flask server that beams real-time data to a clean, browser-based dashboard.

---

## 🛠️ Tech Stack

* **Python 3.14+**
* **Pygame-CE:** For low-latency graphics and audio synthesis.
* **Flask-SocketIO:** For real-time data streaming to the browser.
* **Mido:** For MIDI hardware communication.
* **Sounddevice & NumPy:** For high-speed digital signal processing (DSP).

---

## ⚡ Quick Start

### 1. Installation
Clone the repository and install the dependencies:

```bash
git clone [https://github.com/puday006/Live-Tracker-And-Detector.git](https://github.com/puday006/Live-Tracker-And-Detector.git)
cd Live-Tracker-And-Detector
python -m venv venv
venv\Scripts\activate
pip install flask flask-socketio simple-websocket mido sounddevice numpy pygame-ce
