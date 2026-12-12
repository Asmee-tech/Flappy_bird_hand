import pygame
import random
from pygame.locals import *
import cv2
import mediapipe as mp

pygame.init()
screen = pygame.display.set_mode((864,768))
clock = pygame.time.Clock()
framer = 60
pygame.display.set_caption("Flappy Bird")
font = pygame.font.SysFont("Merlin",50)

mp_hands=mp.solutions.hands
mp_draw=mp.solutions.drawing_utils
hands=mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7)
cam=cv2.VideoCapture(0)

open_palm=False
gesture="NO HAND DETECTED"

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

# gaming variables
gscroll = 0
scrspe = 5
fly = False
gameo = False
pipegap = 160
pifreq = 2000
score = 0
pipepass = False
lastpigen = pygame.time.get_ticks()-pifreq

# images
bgload = pygame.image.load("Bg_Flappy.png")
groload = pygame.image.load("ground.png")
resload = pygame.image.load("restart.png")

def text(txt,font,txtcol,x,y):
    txthold = font.render(txt,True,txtcol)
    screen.blit(txthold,(x,y))

def res():
    global score
    pipegrp.empty()
    birdobj.rect.x = 100
    birdobj.rect.y = 384
    birdobj.vertspe = 0
    score = 0

# ---------------- BIRD ----------------
class bird(pygame.sprite.Sprite):
    def __init__(self,x,y):
        super().__init__()
        self.birdimgs=[]
        self.index=0
        self.countingbirds=0

        for i in range(1,4):
            birdload=pygame.image.load(f"bird{i}.png")
            self.birdimgs.append(birdload)

        self.image=self.birdimgs[self.index]
        self.rect=self.image.get_rect()
        self.rect.center=[x,y]
        self.vertspe=0

    def update(self):
        global fly,gameo,open_palm

        # gravity
        if fly:
            self.vertspe += 0.4
            if self.vertspe > 8:
                self.vertspe = 8
            self.rect.y += int(self.vertspe)

        # animation
        if not gameo:
            if open_palm and not self.clicked:
                self.clicked==True
                self.vertspe=-5
            if not open_palm:
                self.clicked=False
                    
            flapcooldown=5
            self.countingbirds+=1
            if self.countingbirds>flapcooldown:
                self.countingbirds=0
                self.index=(self.index+1)%3

            self.image=pygame.transform.rotate(self.birdimgs[self.index],self.vertspe*-5)
        else:
            self.image=pygame.transform.rotate(self.birdimgs[self.index],-90)

# ---------------- PIPE ----------------
class pipe(pygame.sprite.Sprite):
    def __init__(self,x,y,pos):
        super().__init__()
        self.image=pygame.image.load("pipe.png")
        self.rect=self.image.get_rect()

        if pos==1:
            self.image=pygame.transform.flip(self.image,False,True)
            self.rect.bottomleft=[x,y-int(pipegap/2)]
        else:
            self.rect.topleft=[x,y+int(pipegap/2)]

    def update(self):
        self.rect.x-=scrspe
        if self.rect.right<0:
            self.kill()

# ---------------- RESTART BUTTON ----------------
class restart():
    def __init__(self,x,y,img):
        self.img=img
        self.rect=self.img.get_rect()
        self.rect.topleft=(x,y)

    def draw(self):
        pressed=False
        mpos=pygame.mouse.get_pos()
        if self.rect.collidepoint(mpos):
            if pygame.mouse.get_pressed()[0]==1:
                pressed=True
        screen.blit(self.img,(self.rect.x,self.rect.y))
        return pressed

# objects
re = restart(432,384,resload)
birdobj = bird(100,384)
birdgrp = pygame.sprite.Group(birdobj)
pipegrp = pygame.sprite.Group()

# ---------------- MAIN LOOP ----------------
run=True
while run:
    clock.tick(framer)

    # cam input
    ret,img=cam.read()
    open_palm=False
    rgb_img=cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
    results=hands.process(rgb_img)
    gesture="NO HAND DETECTED"
    if results.multi_hand_landmarks:
        for marks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img,marks,mp_hands.HAND_CONNECTIONS)
            gesture=detect_gesture(marks)
            if gesture=="OPEN PALM":
                open_palm=True
    cv2.putText(img,gesture,(30,60),cv2.FONT_HERSHEY_TRIPLEX,1,(255,0,0),2)
    cv2.imshow("Hand Tracking",img)
    if cv2.waitKey(1)& 0xFF==ord('q'):
        run=False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run=False

        if event.type == KEYDOWN and event.key == K_SPACE and not gameo:
            fly=True
            birdobj.vertspe = -8

    screen.blit(bgload,(0,0))

    birdgrp.update()
    birdgrp.draw(screen)

    pipegrp.draw(screen)
    screen.blit(groload,(gscroll,600))

    # score
    if len(pipegrp)>0:
        bird1=birdgrp.sprites()[0]
        first_pipe=pipegrp.sprites()[0]

        if bird1.rect.left>first_pipe.rect.left and bird1.rect.right<first_pipe.rect.right and not pipepass:
            pipepass=True

        if pipepass and bird1.rect.left>first_pipe.rect.right:
            score+=1
            pipepass=False

    text(str(score),font,"red",20,20)

    # ground scroll
    gscroll-=scrspe
    if abs(gscroll)>37:
        gscroll=0

    # collision
    if pygame.sprite.groupcollide(birdgrp,pipegrp,False,False) or birdobj.rect.top<0 or birdobj.rect.bottom>600:
        gameo=True

    # pipes
    if fly and not gameo:
        curtime=pygame.time.get_ticks()
        if curtime-lastpigen>pifreq:
            pipeheight=random.randint(-150,150)
            pipegrp.add(pipe(864,384+pipeheight,1))
            pipegrp.add(pipe(864,384+pipeheight,-1))
            lastpigen=curtime
        pipegrp.update()

    # restart
    if gameo:
        if re.draw():
            gameo=False
            fly=False
            res()

    pygame.display.update()

pygame.quit()