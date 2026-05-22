import cv2
import numpy as np
from cvzone.HandTrackingModule import HandDetector
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL
import screen_brightness_control as sbc
from math import hypot

# Initialize webcam
capture = cv2.VideoCapture(0)

# Hand detector (single hand, confidence threshold)
detector = HandDetector(maxHands=1, detectionCon=0.7)

# Audio setup
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = interface.QueryInterface(IAudioEndpointVolume)
volume_min, volume_max = volume.GetVolumeRange()[:2]

while True:
    success, frame = capture.read()
    if not success:
        break

    # Detect hands
    hands, frame = detector.findHands(frame)

    if hands:
        hand = hands[0]
        lm_list = hand["lmList"]

        # Thumb tip (id 4) and index tip (id 8)
        t_x, t_y = lm_list[4][0:2]
        i_x, i_y = lm_list[8][0:2]

        # Volume control distance
        distance_volume = hypot(i_x - t_x, i_y - t_y)
        volume_level = np.interp(distance_volume, [20, 200], [volume_min, volume_max])
        volume.SetMasterVolumeLevel(volume_level, None)

        cv2.putText(frame, f"Volume Dist: {int(distance_volume)}", (10, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

        # Index tip (id 8) and middle finger tip (id 12)
        m_x, m_y = lm_list[12][0:2]
        distance_brightness = hypot(i_x - m_x, i_y - m_y)
        brightness_level = np.interp(distance_brightness, [20, 200], [0, 100])

        try:
            sbc.set_brightness(int(brightness_level))
        except Exception:
            pass

        cv2.putText(frame, f"Brightness Dist: {int(distance_brightness)}", (10, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)

    # Show frame
    cv2.imshow("Hand Volume + Brightness Control", frame)

    # Exit on 'q'
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

capture.release()
cv2.destroyAllWindows()
