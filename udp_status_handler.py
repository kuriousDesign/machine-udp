import socket
import time
import logging

from data_types.udp_rc_status_data import udpStatusData as DataType, parse_udp_packet, UDP_STATUS_PACKET_SIZE
# Define IP and port
#UDP_IP = "192.168.1.113" #this is the ip address of this laptop
UDP_IP = "172.16.1.213" #this is the ip address of this laptop
UDP_PORT = 5001          #this is the port you want to open on your own laptop to receive data

# Configure logging
logging.basicConfig(level=logging.INFO)

def main():
    # Create the UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((UDP_IP, UDP_PORT))

    try:
        while True:
            data_bytes, addr = sock.recvfrom(UDP_STATUS_PACKET_SIZE)  # Expect packet size plus UDP header
            joke = len(data_bytes)
            packet_size_sent = len(data_bytes)
            #logging.info(f"Received packet from {addr}")
            parsed_data:DataType = parse_udp_packet(data_bytes)
            workcellStatus = parsed_data.workcellSts
            digital_outputs = parsed_data.digitalOutputs
            digital_inputs = parsed_data.digitalInputs
            packMlMode = parsed_data.workcellSts.packmlMode
            packMlState = parsed_data.workcellSts.packmlState
            axisRy = parsed_data.axes[0]
            print(workcellStatus.packmlState)

            #print("axisRY axisMode: " + str(parsed_data.axes[0].axisMode))
            #print("axisRY state: " + str(parsed_data.axes[0].state))
           #print("axisRY controllerMode: " + str(parsed_data.axes[0].controllerMode))
            #print("axisRY homingState: " + str(parsed_data.axes[0].homingState))
            #print("axisRY error: " + str(parsed_data.axes[0].error))

            #print("axisRY actualPos: " + str(parsed_data.axes[0].actPosition_mm))
            #print("step: " + str(parsed_data.lnrDevStep))
            #time.sleep(1)  # Simulate processing time
    except KeyboardInterrupt:
        logging.info("Shutting down UDP receiver.")
    finally:
        sock.close()


if __name__ == "__main__":
    main()  # Queue for raw UDP data
