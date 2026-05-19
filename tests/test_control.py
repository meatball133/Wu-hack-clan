
from wu_hack_clan.control.controller import send_instruction, translate_instruction_to_can
import wu_hack_clan.control.controller as ctrl

def test_translate_instruction_pedal_checksum():
    # Example logic mapping
    ctrl.counter = 11
    acc = 225
    steer = 0
    brake = 0
    can_msg = translate_instruction_to_can(acc, steer, brake)
    assert can_msg.SecondAccPedal_Position == 225
    assert can_msg.SecondAccPedal_Counter == 11
    assert can_msg.SecondAccPedal_Checksum == 10

def test_translate_instruction_steering_checksum():
    ctrl.counter = 11
    acc = 0
    steer = 750
    brake = 0
    can_msg = translate_instruction_to_can(acc, steer, brake)
    assert can_msg.RSBBU_BBNetworkFASSteerRequest == 750
    assert can_msg.RSBBU_BBNetworkFASReqControlMode == 1
    assert can_msg.RSBBU_BBNetworkRemoteCounter == 11
    assert can_msg.RSBBU_BBNetworkRemoteChecksum == 5
