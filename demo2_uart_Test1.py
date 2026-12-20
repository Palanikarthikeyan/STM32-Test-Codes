
import serial
import time

PORT = "COM4"
BAUD = 115200

try:
    with serial.Serial(
        port=PORT,
        baudrate=BAUD,
        timeout=3
    ) as stm32:

        print("COM port opened:", stm32.port)

        stm32.reset_input_buffer()

        message = b"HELLO STM32\r\n"
        stm32.write(message)
        stm32.flush()

        print("Sent:", repr(message))

        time.sleep(1)

        response = stm32.read(100)

        print("Received bytes:", len(response))
        print("Raw response:", repr(response))
        print("Decoded response:",
              response.decode(errors="replace"))

        if response:
            print("Data received from serial interface")
        else:
            print("No response received within timeout")

except serial.SerialException as error:
    print("Serial communication error:", error)
