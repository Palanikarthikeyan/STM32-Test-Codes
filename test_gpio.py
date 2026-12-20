import serial
import pytest

@pytest.fixture(scope="module")
def pcb():
    with serial.Serial(
        "COM3", 115200, timeout=2
    ) as connection:
        yield connection

def send_command(pcb, command):
    pcb.write((command + "\n").encode())
    return pcb.readline().decode().strip()

def test_led_on(pcb):
    assert send_command(pcb, "LED_ON") == "OK"

def test_led_off(pcb):
    assert send_command(pcb, "LED_OFF") == "OK"

def test_gpio_high(pcb):
    assert send_command(pcb, "GPIO_HIGH") == "OK"
    assert send_command(pcb, "READ_INPUT") == "1"

def test_gpio_low(pcb):
    assert send_command(pcb, "GPIO_LOW") == "OK"
    assert send_command(pcb, "READ_INPUT") == "0"