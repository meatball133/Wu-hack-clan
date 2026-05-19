from ctypes import *
import math
import can
import time

class BBU_BBNet_09P(Structure):
    _fields_ = [
        ("SecondAccPedal_Position", c_uint, 8),  # 8 bits
        ("SecondAccPedal_Counter", c_uint, 4),  # 4 bits
        ("SecondAccPedal_Checksum", c_uint, 4),  # 4 bits
        ("RSBBU_BBNetworkRemoteCounter", c_uint, 4),  # 4 bits
        ("RSBBU_BBNetworkRemoteChecksum", c_uint, 4),  # 4 bits
        ("RSBBU_BBNetworkFASSteerRequest", c_int, 10),  # 10 bits
        ("RSBBU_BBNetworkFASReqControlMode", c_uint, 3),  # 4 bits
        ("BBNetProportionalBrakeReqMode", c_uint, 2),  # 4 bits
        ("BBNetProportionalBrakeRequest", c_uint, 8),  # 10 bits        
    ]

#my_bus = can.ThreadSafeBus(interface='något', channel='BBU_BBNet_09P', bitrate=256000) # Måste kolla värdena här
#counter = 0
class Controller:
    def __init__(self, q):
        self.q = q
        self.bus =  can.ThreadSafeBus(interface='något', channel='BBU_BBNet_09P', bitrate=256000) # Måste kolla värdena här
        self.counter = 0
        self.acc = 0
        self.steer = 500
        self.brake = 0


        # settings:
        self.max_acc = 50 # max_acc is 20% of the actual max
        self.max_break = 125 # max_break is 50% of the actual max
        self.max_steering = 200


    # sum_byte = pedal_position (8 bits) + counter (4 bits) 
    # checksum = (sum_byte + (sum_byte >> 4)) & 0x0F
    def translate_instruction_to_can(self, acc, steer, brake):
        # Translates the instruction into a CAN message format
        can_message = BBU_BBNet_09P()

        # Accelartion:

        sum_byte = acc + (self.counter % 16)
        check_sum = (sum_byte + (sum_byte >> 4)) & 0x0F
        can_message.SecondAccPedal_Position = acc # save the value of the pedal_position
        can_message.SecondAccPedal_Checksum = check_sum # save the value of the check_sum
        can_message.SecondAccPedal_Counter = self.counter % 16 # save the value of the counter

        # Steering:
        sum_byte = steer + (steer >> 8) + (steer != 0) + (self.counter << 3) + 0x08
        check_sum = (sum_byte + (sum_byte >> 4)) & 0x0F
        can_message.RSBBU_BBNetworkRemoteCounter = self.counter
        can_message.RSBBU_BBNetworkRemoteChecksum = check_sum
        can_message.RSBBU_BBNetworkFASSteerRequest = steer 
        can_message.RSBBU_BBNetworkFASReqControlMode = (steer != 0)

        # Brake:
        can_message.BBNetProportionalBrakeReqMode = (brake != 0)
        can_message.BBNetProportionalBrakeRequest = brake

        # Fill in the fields of can_message based on the instruction
        return can_message
    
    def send_instruction(self, navigation_target, positioning_data, settings):
        x_target, y_target = navigation_target


        data = self.q.get()

        x = data.GPSData_Longitude # current x-position of the truck
        y = data.GPSData_Latitude # current y-position of the truck

        speed = (data.GPSData_VehSpeed) # current speed of the truck in km/h
        distance = math.sqrt((x_target - x)^2 + (y_target - y)^2) # calculate the current distance between the truck and destination, pythagoras
        if (distance < speed * 0.05 and self.brake < self.max_break): # if target distance < calculated break distance
            self.acc = 0 # release accelerator
            self.brake += 0.05  # brake
        
        if (distance > speed * 0.05 and self.acc < self.max_acc): # if target distance > calculated break distance
            self.acc += 0.05 # speed up
            if self.brake > 0:
                self.brake = max(self.brake - 0.05, 0) # release brake

        if (x_target > 0 and y_target > 0):
            angle = math.atan((x_target - x) / (y_target - y)) # angle for turning
        if (x_target > 0 and y_target < 0):
            angle = (180 - math.atan((x_target - x) / (y_target - y))) 
        if (x_target < 0 and y_target < 0):
            angle = (180 + math.atan((x_target - x) / (y_target - y)))
        if (x_target < 0 and y_target > 0):
            angle = (360 - math.atan((x_target - x) / (y_target - y)))

        direction = ((angle - data.GPSData_Direction) % 360) - 180 
        if (direction > 0 and self.steer < self.max_steering): # turn right 
            self.steer = 510
        if (direction < 0 and self.steer > -self.max_steering): # turn left 
            self.steer = 490
            
        # Sends an updated instruction to the truck via CAN bus
        instruction = self.translate_instruction_to_can(self.acc, self.steer, self.brake)
        message = can.Message(arbitration_id=0x09, data=bytes(instruction))
        self.bus.send(message) # send messages every 20ms

    def main(self): # send message every 20ms
        while True:
            self.send_instruction(navigation_target=None, positioning_data=None, settings=None)
            time.sleep(0.02) # Sleep for 20ms
            self.counter += 1 # Increment the counter for each message sent