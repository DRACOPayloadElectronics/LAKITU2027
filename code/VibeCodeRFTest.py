
import serial
import time
import os

# ==================================
# CONFIGURATION
# ==================================

PORT = "/dev/ttyAMA0"  # Raspberry Pi GPIO UART
BAUD_RATE = 115200
DURATION = 10          # Seconds

# Rangefinder commands
START = bytes.fromhex("55 02 02 20 00 75")
STOP  = bytes.fromhex("55 00 02 00 00 57")


# ==================================
# READ SERIAL FRAME
# ==================================

def read_frame(ser):
    # Find header
    while True:
        header = ser.read(1)
        

        if not header:
            print('Not')
            return None

        if header == b'\x55':
            break

    # Command and payload length
    fields = ser.read(2)

    if len(fields) != 2:
        return None

    cmd, length = fields

    if length > 16:
        return None

    # Read data and checksum
    payload = ser.read(length + 1)

    if len(payload) != length + 1:
        return None

    frame = b'\x55' + fields + payload

    # Calculate XOR checksum
    checksum = 0

    for byte in frame[:-1]:
        checksum ^= byte

    if checksum != frame[-1]:
        print("Checksum error")
        return None

    return frame


# ==================================
# DECODE DISTANCE
# ==================================

def decode_frame(frame):
    cmd = frame[1]
    data = frame[3:-1]

    if cmd not in (0x01, 0x02):
        return

    if len(data) != 7:
        return

    status = data[0]

    # Extract 24-bit distance value
    raw_distance = int.from_bytes(
        data[1:4],
        byteorder="big"
    )

    # Keep raw units until scale is confirmed
    target_detected = status in (0x28, 0x38)

    print("---------------------------")
    print(f"Status: 0x{status:02X}")
    print(f"Target detected: {target_detected}")
    print(f"Raw distance: {raw_distance}")
    print(f"Distance / 10: {raw_distance / 10:.2f}")
    print(f"APD voltage: {data[5]}")
    print(f"APD temperature: {data[6]} C")


# ==================================
# MAIN RANGEFINDER TEST
# ==================================

def test_rangefinder():

    if not os.path.exists(PORT):
        print(f"ERROR: Serial port {PORT} not found.")
        print("Available serial ports:")

        from serial.tools import list_ports

        for port in list_ports.comports():
            print(port.device)

        return

    ser = None

    try:
        ser = serial.Serial(
            port=PORT,
            baudrate=BAUD_RATE,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=0.2
        )

        print("Connected to:", PORT)

        # Stop previous operation
        ser.write(STOP)
        ser.flush()

        time.sleep(0.3)
        ser.reset_input_buffer()

        # Start ranging
        ser.write(START)
        ser.flush()

        print("Rangefinder STARTED")

        start_time = time.monotonic()
        valid_frames = 0

        while time.monotonic() - start_time < DURATION:

            frame = read_frame(ser)

            if frame:
                valid_frames += 1

                print("RX:", frame.hex(" ").upper())

                decode_frame(frame)

        print("\nTest completed")
        print("Valid frames:", valid_frames)

        if valid_frames == 0:
            print("No valid responses received.")
            print("Check UART wiring and configuration.")

    except serial.SerialException as error:
        print("Serial error:", error)

    except KeyboardInterrupt:
        print("Interrupted by user.")

    finally:
        if ser is not None and ser.is_open:
            try:
                ser.write(STOP)
                ser.flush()
                print("Rangefinder STOP command sent")
            except serial.SerialException as error:
                print("Could not send STOP:", error)
            finally:
                ser.close()


# ==================================
# EXECUTE
# ==================================

if __name__ == "__main__":
    test_rangefinder()
