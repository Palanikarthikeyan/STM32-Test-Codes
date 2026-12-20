import serial
import time
import logging

logging.basicConfig(
    filename="all_motor_test.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

COM_PORT = "COM3"
BAUD_RATE = 115200

# Store customer-approved commands and responses
motor_tests = []

for motor_id in range(1, 9):

    print(f"\nConfiguration for Motor {motor_id}")

    command = input("Enter approved motor command: ").strip()

    expected = input(
        "Enter expected success response: "
    ).strip()

    if not command or not expected:
        raise ValueError("Command and response are required")

    motor_tests.append({
        "motor_id": motor_id,
        "command": command,
        "expected": expected
    })


def test_motor(pcba, motor):

    motor_id = motor["motor_id"]
    command = motor["command"]
    expected = motor["expected"]

    print(f"\nTesting Motor {motor_id}")

    approval = input(
        "Safe to execute this motor test? (yes/no): "
    )

    if approval.strip().lower() != "yes":
        return "SKIPPED"

    logging.info("Testing Motor %s", motor_id)

    pcba.reset_input_buffer()

    pcba.write((command + "\r\n").encode())

    # Capture response within a defined timeout
    response = bytearray()

    deadline = time.monotonic() + 5

    while time.monotonic() < deadline:

        data = pcba.read(pcba.in_waiting or 1)

        if data:
            response.extend(data)

    response = response.decode(errors="replace")

    print("Response:", response)

    logging.info("Motor %s response: %s", motor_id, response)

    if not response.strip():
        return "TIMEOUT"

    if "FAIL" in response.upper() or \
       "ERROR" in response.upper():
        return "FAIL"

    # Compare complete response lines
    response_lines = [
        line.strip() for line in response.splitlines()
    ]

    if expected not in response_lines:
        return "INCONCLUSIVE"

    # Verify physical motor movement
    rotation = input(
        "Did the motor rotate as expected? (yes/no): "
    )

    if rotation.strip().lower() == "yes":
        return "PASS"

    return "FAIL"


results = {}

try:

    with serial.Serial(
        COM_PORT,
        BAUD_RATE,
        timeout=0.2
    ) as pcba:

        time.sleep(2)

        for motor in motor_tests:

            motor_id = motor["motor_id"]

            result = test_motor(pcba, motor)

            results[motor_id] = result

            logging.info(
                "Motor %s result: %s",
                motor_id,
                result
            )

            print(f"Motor {motor_id}: {result}")

            # Do not continue after an unverified result
            if result != "PASS":
                print("Stopping sequence for investigation")
                break

except serial.SerialException as e:
    logging.error("Communication error: %s", e)
    print("Communication error:", e)


# Consolidated test report
print("\n======= MOTOR TEST REPORT =======")

for motor_id in range(1, 9):

    result = results.get(motor_id, "NOT TESTED")

    print(f"Motor {motor_id}: {result}")

passed = sum(
    result == "PASS" for result in results.values()
)

failed = sum(
    result == "FAIL" for result in results.values()
)

print("\nTotal Motors: 8")
print("Passed:", passed)
print("Failed:", failed)

if passed == 8:
    print("Overall Motor Test: PASS")
else:
    print("Overall Motor Test: NOT PASSED")