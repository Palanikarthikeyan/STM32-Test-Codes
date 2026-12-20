
import subprocess
import re
import time

CLI = (
    r"C:\Program Files\STMicroelectronics"
    r"\STM32Cube\STM32CubeProgrammer\bin"
    r"\STM32_Programmer_CLI.exe"
)

def read_register(address):
    result = subprocess.run(
        [CLI, "-c", "port=SWD",
         "-r32", hex(address), "1"],
        capture_output=True,
        text=True,
        timeout=15
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stdout + result.stderr
        )

    pattern = rf"0x{address:08X}\s*:\s*([0-9A-Fa-f]{{8}})"
    match = re.search(pattern, result.stdout, re.I)

    if not match:
        raise RuntimeError("Register read failed")

    return int(match.group(1), 16)


GPIOA_MODER = 0x40020000
GPIOA_IDR = 0x40020010

print("STM32 USER Button Test")
print("----------------------")

try:
    mode = read_register(GPIOA_MODER) & 0x3
    print("PA0 mode:", format(mode, "02b"))

    if mode != 0:
        print("RESULT: NOT TESTED")
        print("PA0 is not configured as digital input")
    else:
        print("Release the blue USER button.")
        input("Press ENTER when ready...")

        released = read_register(GPIOA_IDR) & 1
        print("Released state:", released)

        print("Press and HOLD the blue USER button.")
        input("While holding, press ENTER...")

        pressed = read_register(GPIOA_IDR) & 1
        print("Pressed state:", pressed)

        if released == 0 and pressed == 1:
            print("RESULT: PASS")
        else:
            print("RESULT: FAIL")
            print("Button transition not detected")

except Exception as error:
    print("RESULT: ERROR")
    print(error)
