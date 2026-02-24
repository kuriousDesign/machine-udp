from enum import Enum, IntEnum
import socket
import time
from data_types.udp_receive_data_packet import UpdReceiveDataPacket
import math
from data_types.udp_rc_status_data import *
from data_types.enums import *
import select

PERIOD_SEC = 5.0
PERIOD_BSY_SEC = 5.0
UDP_IP_SEND = '192.168.71.2'
UDP_PORT_SEND = 5010
UDP_PORT_RECEIVE = 5011
#SEND_RATE_HZ = 500
SCAN_TIME_US = 1e3

class RcController:
    def __init__(self):
        self.state = PackmlState.ABORTING
        self.state_name = ''
        self.errors_present: bool = False

        # I/O DATA
        self.cmd = UpdReceiveDataPacket()
        self.codesys_sts : udpStatusData = None
        self.orch_cmd = DeviceCmds.NONE

        # State monitoring
        self.step_start_time_ms = 0.0
        self.step_time_ms = 0.0
        self.last_scan_time_us = 0.0    #used to control scan rate
        self.time_start_us = 0.0        #used to control scan rate
        self.time_now_us = 0.0          #general use
        self.prev_timestamp = None
        self.is_startup_scan = True
        self.is_send_scan = True

        # UDP SEND
        self.udp_port_send = UDP_PORT_SEND
        self.udp_socket_send = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_socket_send.setblocking(False)

        #UDP RECEIVE
        self.udp_port_listen = UDP_PORT_RECEIVE
        self.udp_socket_listen = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.udp_socket_listen.bind(('', self.udp_port_listen))
        self.udp_socket_listen.setblocking(False)
        self.transition_to(PackmlState.ABORTING)
    
    def transition_to(self, new_state):
        print(f"Transitioning from {PackmlState.get_state_name(self.state.value)} to {PackmlState.get_state_name(new_state.value)}")
        self.state = new_state
        self.state_name = PackmlState.get_state_name(new_state.value)
        self.step_start_time_ms = self.time_now_us/1e3
    
    def reset(self):
        pass

    def stop(self):
        if self.state == PackmlState.RUNNING:
            self.transition_to(PackmlState.STOPPING)

    def listenToOrchestrator(self):
        # Listen to orchestrator for commands
        # TODO: get command data frome OPCUA Server
        # get data from OPCUA server
        # self.orch_cmd = get_orchestrator_cmd()
        """
        match self.state:
            case PackmlState.ABORTED:
                return DeviceCmds.RESET
            case PackmlState.STARTING:
                return DeviceCmds.START
        """
        return DeviceCmds.NONE

    def handleUdpData(self):
        """Listen to UDP data from CoDeSys"""
        ready = select.select([self.udp_socket_listen], [], [], 0)  # Check for incoming data (timeout=0 means non-blocking)
        if ready[0]:  # If socket is ready to be read
            data_bytes, addr = self.udp_socket_listen.recvfrom(UDP_STATUS_PACKET_SIZE)
            return parse_udp_packet(data_bytes)

    def sendUdpData(self):
        # Send data to CoDeSys 

        self.cmd.timestamp = round(self.time_now_us)
        if self.prev_timestamp is None:
            self.prev_timestamp = self.cmd.timestamp
        else:
            time_since_last_send_us = float(self.cmd.timestamp - self.prev_timestamp)/1e3
            #print(f"time_since_last_send_us: {time_since_last_send_us} us")
            
            if self.is_send_scan:
                pass
            elif time_since_last_send_us < 2.0*SCAN_TIME_US:
                return
                
            if time_since_last_send_us > 2.0*SCAN_TIME_US * 1.1:
                print("Error: send time exceeded: ", time_since_last_send_us, 'us')

        self.cmd.sysTimeUTC_ns = int(time.time_ns())
        self.cmd.schemaVersion = 4
        #self.cmd.workcellCmd.packmlMode = PackmlMode.AUTO
        #self.cmd.workcellCmd.packmlCmd = PackmlState.EXECUTE
        self.udp_socket_send.sendto(self.cmd.pack(), (UDP_IP_SEND, self.udp_port_send))
        self.prev_timestamp = self.cmd.timestamp


    def run(self):
        self.time_now_us = float(time.time_ns())/1e3
        self.codesys_sts = self.handleUdpData()
        if not self.codesys_sts:
            # wait for codesys status data
            
            #return
            pass
        
        actual_scan_time_us = self.time_now_us - self.last_scan_time_us
        if  actual_scan_time_us >= SCAN_TIME_US:
            #print(f"Actual scan time: {actual_scan_time_us} us")
            self.is_send_scan = True
            if actual_scan_time_us >SCAN_TIME_US * 5.0 and not self.is_startup_scan:
                #print("Error: Scan time exceeded")
                print(f"Actual scan time exceeded: {actual_scan_time_us} us") 
                
           

            self.is_startup_scan = False
            self.last_scan_time_us = self.time_now_us
         
            self.step_time_ms = self.time_now_us/1e3 - self.step_start_time_ms
            
            self.orch_cmd = self.listenToOrchestrator()
            #self.cmd.workcellCmd.packmlCmd = RcPackmlCmd.NONE #clear this before the scan

            # if self.codesys_sts.workcellSts.packmlState == PackmlState.ABORTED or self.codesys_sts.workcellSts.alarm != 0 or self.errors_present:
            #     if self.state != PackmlState.ABORTED and self.state != PackmlState.ABORTING and self.state != PackmlState.CLEARING:

                    
            #         if self.errors_present:
            #             print("Error: Errors present, jumping to ABORTING state")
            #         else:
            #             print("Error: Codesys is in ABORTED or has an error, jumping to ABORTING state")
            #         self.transition_to(PackmlState.ABORTING)

            # match self.state:
            #     case PackmlState.ABORTING:
            #         self.cmd.axes[EnumAxis.RobotGantryY].axisMode = RcAxisMode.NoneMode
            #         self.cmd.axes[EnumAxis.BandSeparatorY].axisMode = RcAxisMode.NoneMode
            #         self.cmd.axes[EnumAxis.RobotGantryY].velocity_mmps = 0.0
            #         self.cmd.axes[EnumAxis.BandSeparatorY].position_mm = self.cmd.axes[EnumAxis.BandSeparatorY].position_mm #maintain last position

            #         if self.errors_present:
            #             self.cmd.workcellCmd.packmlCmd = RcPackmlCmd.ABORT
            #             if self.codesys_sts.workcellSts.packmlState == PackmlState.ABORTED:
            #                 self.transition_to(PackmlState.ABORTED)

            #         elif self.codesys_sts.workcellSts.packmlState == PackmlState.ABORTED or self.codesys_sts.workcellSts.packmlState == PackmlState.STOPPED:
            #             self.transition_to(PackmlState.ABORTED)
            #         elif self.codesys_sts.workcellSts.packmlState == PackmlState.IDLE:
            #             self.transition_to(PackmlState.IDLE)
                        
            #     case PackmlState.ABORTED:
            #         self.cmd.axes[EnumAxis.RobotGantryY].axisMode = RcAxisMode.NoneMode
            #         self.cmd.workcellCmd.packmlMode = PackmlMode.AUTO
            #         if self.orch_cmd == DeviceCmds.RESET or True:
            #             if self.codesys_sts.workcellSts.packmlMode == PackmlMode.AUTO:
            #                 if (self.codesys_sts.workcellSts.packmlState == PackmlState.ABORTED or self.codesys_sts.workcellSts.packmlState == PackmlState.STOPPED) and not self.errors_present:
            #                     if self.codesys_sts.workcellSts.alarm == 0:
            #                         self.transition_to(PackmlState.CLEARING)
            #                     else:
            #                         #self.transition_to(PackmlState.CLEARING)
            #                         pass

            #             else:
            #                 print("Error: Codesys is not in AUTO mode")
            #                 self.errors_present = True
   
            #     case PackmlState.CLEARING:
            #         self.errors_present = False
            #         #self.cmd.workcellCmd.packmlCmd = RcPackmlCmd.CLEAR
            #         if self.codesys_sts.workcellSts.packmlState == PackmlState.STOPPED:
            #             self.transition_to(PackmlState.STOPPED)
            #         elif True or self.step_time_ms < 1000:
            #             self.cmd.workcellCmd.packmlCmd = RcPackmlCmd.CLEAR
            #         else:
            #             print("Clearing not possible because it is taking too long")
            #             #self.transition_to(PackmlState.ABORTING)

            #     case PackmlState.STOPPED:
            #         #print("Inactive")
            #         self.cmd.axes[EnumAxis.RobotGantryY].axisMode = RcAxisMode.NoneMode
            #         self.cmd.workcellCmd.packmlCmd = RcPackmlCmd.RESET
            #         if self.codesys_sts.workcellSts.packmlState == PackmlState.RESETTING:
            #             self.transition_to(PackmlState.RESETTING)
            #         elif self.codesys_sts.workcellSts.packmlState == PackmlState.IDLE:
            #             self.transition_to(PackmlState.IDLE)

            #     case PackmlState.RESETTING:
            #         if self.codesys_sts.workcellSts.packmlState == PackmlState.IDLE:
            #             self.transition_to(PackmlState.IDLE)

            #     case PackmlState.IDLE:
            #         if True or self.orch_cmd == DeviceCmds.START:
            #             self.cmd.workcellCmd.packmlCmd = RcPackmlCmd.START
            #             if self.codesys_sts.workcellSts.packmlState == PackmlState.STARTING:
            #                 self.transition_to(PackmlState.STARTING)

            #     case PackmlState.STARTING:
            #         if self.codesys_sts.workcellSts.packmlState == PackmlState.EXECUTE:
            #             self.time_start_us = self.time_now_us
            #             self.transition_to(PackmlState.EXECUTE)

            #     case PackmlState.EXECUTE:
            #         self.cmd.axes[EnumAxis.RobotGantryY].axisMode = RcAxisMode.Streaming
            #         self.cmd.axes[EnumAxis.BandSeparatorY].axisMode = RcAxisMode.Waypoint
            #         t_sec = float(self.time_now_us - self.time_start_us)/1e6
            #         self.cmd.axes[EnumAxis.RobotGantryY].velocity_mmps = 100.0*math.sin(2*math.pi*t_sec/PERIOD_SEC)
            #         #self.cmd.axes[EnumAxis.BandSeparatorY].position_mm = 0.0
            #         if self.step_time_ms > 3000:
            #             if self.codesys_sts.axes[EnumAxis.RobotGantryY].axisMode != RcAxisMode.Streaming:
            #                 print("error: RY streaming sts expected by now")
            #                 self.errors_present = True

            #             if self.codesys_sts.axes[EnumAxis.BandSeparatorY].axisMode != RcAxisMode.Waypoint:
            #                 print("error: BSY rcAxisMode = waypoint expected by now")
            #                 self.errors_present = True
             

            #         t_square_ms = round(t_sec*1000.0) % round(PERIOD_BSY_SEC*1000.0)
            #         if t_square_ms < PERIOD_BSY_SEC*1000.0 /2.0:
            #             self.cmd.axes[EnumAxis.BandSeparatorY].position_mm = 0.0
            #         else:
            #             self.cmd.axes[EnumAxis.BandSeparatorY].position_mm = 80.0
            #             #self.transition_to(PackmlState.STOPPING)
            #     case PackmlState.STOPPING:
            #          self.cmd.axes[EnumAxis.RobotGantryY].axisMode = RcAxisMode.NoneMode
            #          self.cmd.axes[EnumAxis.BandSeparatorY].axisMode = RcAxisMode.NoneMode
            #          self.cmd.axes[EnumAxis.RobotGantryY].velocity_mmps = 0.0
            #          self.cmd.axes[EnumAxis.BandSeparatorY].position_mm = self.cmd.axes[EnumAxis.BandSeparatorY].position_mm #maintain last position

            #     case _:
            #         pass

            self.sendUdpData()

if __name__ == "__main__":
    # Example usage
    sm = RcController()
    while True:
        sm.run()

     
    # sm.reset()    # INACTIVE -> IDLE
    # sm.start()      # IDLE -> RUNNING
    # sm.stop()       # RUNNING -> STOPPING
    # sm.complete_stop()  # STOPPING -> IDLE
    # sm.deactivate()    # IDLE -> INACTIVE