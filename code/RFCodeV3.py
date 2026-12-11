from enum import CONTINUOUS

from Measurement_Filtration import *
import serial
import time
import os

# ==================================
# CONFIGURATION
# ==================================
# Raspberry Pi GPIO UART
PORT = "/dev/ttyAMA0"
BAUD_RATE = 115200
# Seconds
DURATION = 10

STOP = bytes.fromhex("55 00 02 00 00 57")
SINGLE = bytes.fromhex("55 01 02 20 00 76")
CONTINUOUS = bytes.fromhex("55 02 02 20 00 75")
SELF_CHECK = bytes.fromhex("55 03 02 00 00 54")
HIGH_VOLTAGE_REF = bytes.fromhex("55 07 02 05 AA FF")
QUERY_VER = bytes.fromhex("55 CB 02 00 00 9C")


def read(ser):
    while True:
        header = ser.read(1)

        if not header:
            return None

        if header == b'\x55':
            break

    fields = ser.read(2)

    if len(fields) != 2:
        return None

    cmd, length = fields

    if length > 16:
        return None

    payload = ser.read(length + 1)

    if len(payload) != length + 1:
        return None

    frame = b'\x55' + fields + payload

    # print("Declared Payload Lenght: " , length)
    # print("Received payload + checksum: ", len(payload))
    # print("total frame len", len(frame))
    # print("Expected: " , length + 4)
    # print("raw frame ", frame.hex(" ").upper())

    checksum = 0
    for byte in frame[:-1]:
        checksum ^= byte

    if checksum != frame[-1]:
        print("Checksum error")
        return None

    return frame


def decodeDistance(frame):
    if len(frame) < 14:
        print("invalid size")
        return None

    if frame[0] != 0x55:
        print("invalid header")
        return None

    cmd = frame[1]
    length = frame[2]
    data = frame[3:-1]

    if cmd not in (0x01, 0x02):
        print("Invalid command for distance measurement")
        return None

    if len(data) != length:
        print("Invalid length for distance measurment")
        return None

    if length not in (7, 10):
        print("Unsupported response format")
        return None

    #distanceBytes = data[5:8]

 #   rawDist = int.from_bytes(distanceBytes, byteorder='big')

   # distance = rawDist / 10

    finalDistance = int.from_bytes(data[1:4], "big") / 10
    distFeet = finalDistance * 3.24
    # candidate2 = int.from_bytes(data[4:7], "big")/10

    # print("Full payload: ", data.hex(" ").upper())

    print("Distance Bytes: ", data[1:4].hex(" ").upper())

    print("Distance in meters:", finalDistance, "m")

    print("Distance in feet: ", f"{distFeet:0.1f}", "feet")

    curr_time = time.ctime()

    print("Time: ", curr_time)

    # print("Candidate 2: ", data[4:7].hex(" ").upper())

    # print("Candidate 2:", candidate2)

    # print("Dist Bytes: ", distanceBytes.hex(" ").upper())
    # print("Raw Dist: ", rawDist)
    # print("Dist: ", distance)

    return finalDistance
def stopRangefinder(ser):

    ser.write(STOP)
    ser.flush()

    time.sleep(0.5)

    ser.reset_input_buffer()

    print("Rangefinder stopped")
    print("UART input buffer cleared")

def executeFunct(INPUT, ser):
    if INPUT == "END":
        ser.write(STOP)
        ser.flush()
        print("Ending Program.....")
        return False

    elif INPUT == "STOP":
        stopRangefinder(ser)

    elif INPUT == "SINGLE":
        ser.write(SINGLE)
        ser.flush()

        value = read(ser)

        if value is None:
            print("Single Measurement, invalid frame recieved.")

        elif value[1] != 0x01:
            print("Single Measurement, unsupported command recieved.")


        elif value[2] == 7:

            print("Documented single-ranging format")

            decodeDistance(value)


        elif value[2] == 10:

            # print("Observed 10-byte response format")

            # print("RX:", value.hex(" ").upper())

            # print("Distance format not yet verified")

            decodeDistance(value)
    elif INPUT == "SELF_CHECK":

        ser.reset_input_buffer()

        ser.write(SELF_CHECK)
        ser.flush()

        value = read(ser)

        if value is None:
            print("Invalid")

        elif value[1] != 0x03:
            print("Unexpected")

        else:
            data = value[3:-1]

            print("Self-check response received")
            print("Raw frame:", value.hex(" ").upper())
            print("Header:", hex(value[0]))
            print("Command:", hex(value[1]))
            print("Payload length:", value[2])
            print("Payload:", data.hex(" ").upper())
            print("Checksum:", hex(value[-1]))

            for i, byte in enumerate(data):
                print(f"Data[{i}]: 0x{byte:02X} | Decimal: {byte}")

    elif INPUT == "CONTINUOUS":

        try:
            duration = float(input("Enter duration in seconds: "))

            if not 0 < duration <= 10:
                print("Duration must be between 0 and 900 seconds.")
                return True

        except ValueError:
            print("Invalid duration.")
            return True

        values = []
        ser.reset_input_buffer()

        # Start continuous ranging

        ser.write(CONTINUOUS)

        ser.flush()

        print("Continuous ranging started")

        start_time = time.monotonic()

        try:

            while time.monotonic() - start_time < duration:

                value = read(ser)

                if value is None:

                    continue


                elif value[1] != 0x02:

                    print("Unexpected response command")

                    continue


                elif value[2] == 7:

                    print("Documented continuous ranging response")

                    decodeDistance(value)


                elif value[2] == 10:

                    #  print("Observed 10-byte response")

                    #  print("RX:", value.hex(" ").upper())

                    #  print("Distance format not yet verified")

                    values.append(decodeDistance(value))


                else:

                    print("Unknown response format")


        finally:

            stopRangefinder(ser)
            print("Continuous ranging stopped")



        print("Continuous ranging stopped")
        print("Data recollected from RF: ")
        print(f"{values}")
        for k in range(1, 5):
            cleaned = clean_Data(values, k)
            Mad_data = MAD(values, k)

            print(f"Std Dev: {k}")
            print(f"Filtered Data: {cleaned}")
            print(f"Removed: {len(values) - len(cleaned)}")
            print(f"Average: {average(cleaned):.2f}")

            print("Median Absolute Deviation:")
            print(f"Filtered Data: {Mad_data}")
            print(f"Removed: {len(values) - len(Mad_data)}")
            print(f"MAD data: {average(Mad_data):.2f}\n")

            print("-" * 50)




    return True


def rangeFinderInFunction():
    if not os.path.exists(PORT):
        print(f"ERROR: Serial port {PORT} not found.")
        return

    ser = None

    try:
        ser = serial.Serial(
            port=PORT,
            baudrate=BAUD_RATE,
            bytesize=8,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=0.5
        )

        print("Connection established with:", PORT)

        ser.write(STOP)
        ser.flush()

        time.sleep(0.5)
        ser.reset_input_buffer()

        # Main menu
        running = True

        while running:
            INPUT = input(
                "STOP, SINGLE, CONTINUOUS, END, SELF_CHECK: "
            ).strip().upper()

            running = executeFunct(INPUT, ser)

    except serial.SerialException as error:
        print("Serial error:", error)

    except KeyboardInterrupt:
        print("\nProgram interrupted")

    finally:
        if ser is not None and ser.is_open:
            try:
                ser.write(STOP)
                ser.flush()
                print("Rangefinder STOP command sent")

            except serial.SerialException as error:
                print("Shutdown command failed:", error)

            finally:
                ser.close()
                print("UART connection closed")

        print("Program terminated")


if __name__ == "__main__":
    rangeFinderInFunction()


class DLRF_C2:
    # ==================================
    # CONFIGURATION
    # ==================================
    # Raspberry Pi GPIO UART
    PORT = "/dev/ttyAMA0"
    BAUD_RATE = 115200
    # Seconds
    DURATION = 10

    STOP = bytes.fromhex("55 00 02 00 00 57")
    SINGLE = bytes.fromhex("55 01 02 20 00 76")
    CONTINUOUS = bytes.fromhex("55 02 02 20 00 75")
    SELF_CHECK = bytes.fromhex("55 03 02 00 00 54")
    HIGH_VOLTAGE_REF = bytes.fromhex("55 07 02 05 AA FF")
    QUERY_VER = bytes.fromhex("55 CB 02 00 00 9C")

    def __init__(self):
        pass

    def decode_bytes(self):
        pass

    def scan(self):
        pass



