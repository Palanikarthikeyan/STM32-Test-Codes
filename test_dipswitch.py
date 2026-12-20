
import serial
import time

PORT = "COM4"       # Change to target PCBA UART port
BAUD = 115200       # Confirm with PCBA firmware

try:
    with serial.Serial(PORT, BAUD, timeout=2) as board:
        time.sleep(1)
        board.reset_input_buffer()

        command = "dipswitch"
        board.write((command + "\r\n").encode())

        print("Command sent:", command)

        response = board.read_until(b"\n", 256)
        text = response.decode(
            errors="replace"
        ).strip()

        print("Response:", repr(text))

        if not text:
            print("RESULT: NO RESPONSE")
        elif "FAIL" in text.upper():
            print("RESULT: FAIL")
        elif "PASS" in text.upper():
            print("RESULT: PASS (reported by firmware)")
        else:
            print("RESULT: CHECK MANUALLY")

except serial.SerialException as error:
    print("RESULT: CONNECTION ERROR")
    print(error)
