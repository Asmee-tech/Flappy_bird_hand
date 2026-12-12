import cv2
import mediapipe as mp

mp_hands=mp.solutions.hands
mp_draw=mp.solutions.drawing_utils
hands=mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7)
cam=cv2.VideoCapture(0)
def detect_gesture(hand_landmarks):
    lm=hand_landmarks.landmark
    # checking for 4 fingers
    index=lm[8].y < lm [6].y
    middle=lm[12].y < lm[10].y
    ring=lm[16].y < lm[14].y
    pinky=lm[20].y < lm[18].y
    thumb=lm[4].x < lm[3].x
    fingers=[thumb,index,middle,ring,pinky]
    if all(fingers):
        return "OPEN PALM"
    elif not any(fingers):
        return "CLOSED FIST"
    else:
        return "OTHER GESTURE"
while True:
    ret,img=cam.read()
    rgb_img=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    results=hands.process(rgb_img)
    gesture="NO HAND DETECTED"
    if results.multi_hand_landmarks:
        for marks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img,marks,mp_hands.HAND_CONNECTIONS)
            gesture=detect_gesture(marks)
    cv2.putText(img,gesture,(30,60),cv2.FONT_HERSHEY_TRIPLEX,1,(255,0,0),2)
    cv2.imshow("Hand Tracking",img)
    key=cv2.waitKey(10)
    if key==27:
        break