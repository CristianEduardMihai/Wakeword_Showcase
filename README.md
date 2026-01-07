# Wakeword Showcase

A simple Python script to showcase the `openwakeword` library for wakeword detection.

## Description

This script listens to a microphone and detects a wakeword (e.g., "alexa"). When the wakeword is detected, it prints a confirmation to the console. The script is designed to be simple and easy to understand.

I couldn't find an easy to understand example, so I made this one. Enjoy! 

## Requirements

- Python 3.10. This is required because `openwakeword==0.5.1` has this dependency.

## Installation

1.  **Install Python 3.10:**

    ```bash
    sudo add-apt-repository ppa:deadsnakes/ppa
    sudo apt update
    sudo apt install python3.10 python3.10-venv python3.10-dev
    ```

2.  **Create a virtual environment:**

    ```bash
    python3.10 -m venv .venv
    ```

3.  **Activate the virtual environment:**

    ```bash
    source .venv/bin/activate
    ```

4.  **Install the required packages:**

    ```bash
    pip install -r requirements.txt
    ```

## Usage

To run the script, simply execute the following command:

```bash
python wakeword_showcase.py
```

The script will(or should) automatically find the microphone to use. You can change the wakeword to be detected by editing the `wakewords` list in the `wakeword_showcase.py` file.
