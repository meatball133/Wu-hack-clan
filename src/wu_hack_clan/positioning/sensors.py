from ctypes import *
import can

class BBM_BBNet_17P(Structure):
    _fields_ = [
        ("GPSData_Longitude",  c_uint, 32), # 32 bits
        ("GPSData_Latitude", c_uint, 32),  # 32 bits 
        ("GPSData_Time", c_uint, 32),  # 32 bits
        ("GPSData_Direction", c_uint, 16),  # 16 bits
        ("GPSData_HDOP", c_uint, 16),  # 16 bits
        ("GPSData_VehSpeed", c_int, 16),  # 16 bits
        ("GPSData_Altitude", c_uint, 16),  # 16 bits
        ("GPSData_AntennaStat", c_uint, 3),  # 3 bits
        ("GPSData_sg_UB", c_uint, 1),  # 1 bits     
    ]

class GNSS:
    def __init__(self):
        self.bus = can.ThreadSafeBus(interface='något', channel='BBM_BBNet_17P', bitrate=256000) # Måste kolla värdena här
        
    def main(self, q):
        # Reads data from the GNSS sensor and returns it in a structured format
        with can.Notifier(self.bus):
            data = self.bus.recv().data # Read CAN messages and parse them into a structured format
            gnss_data = BBM_BBNet_17P(*data) # Example of parsing the data into a structured format, should be implemented based on actual data structure
            q.put(gnss_data) # Put the parsed data into the queue for further processing
        
class AccelerometerGyro:
    pass

def reality_check(gnss_data, imu_data, previous_points):
    # Calculates if position given by GNSS is likely by earlier observed points
    pass
