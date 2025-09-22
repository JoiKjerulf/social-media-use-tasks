
# Virtual Ball Toss Game 
# version of 'Cyberball' - https://www.ncbi.nlm.nih.gov/pubmed/16817529

# developed by for use as an fMRI task by the Communication Neuroscience Lab
# original Matlab implementation by Josh Carp
# PsychoPy Python version originally by Matt O'Donnell (mbod@asc.upenn.edu)



from psychopy import visual, core, logging, event, gui

import sys
import random

import os


event.globalKeys.clear()                     # remove any earlier bindings
event.globalKeys.add(
    key='escape',
    func=os._exit,           # low-level exit that can’t be intercepted
    func_args=[0],           # 0 = “clean” exit status
    name='hard_quit'
)


# For C-pod to work
import pyxid2
import time

# get a list of all attached XID devices
devices = pyxid2.get_xid_devices()


try:
    dev = devices[0]
except IndexError:
    print("No XID devices found. Please connect a C-pod device.")
    sys.exit()


print(f"C-pod detected: {dev}")
dev.reset_timer()
dev.set_pulse_duration(100)
dev.clear_response_queue()






#################
#  PARAMETERS #
#################

maxTime=178
maxTrials=178
holder=1
round=1
trialCnt=0
rndCnt=0
condition="FBALL"

instructions1 = '''

Í þessum leik átt þú að kasta bolta fram og til baka með tveimur öðrum í gegnum netið. Þú munt sjá þá á skjánum. Þegar boltanum er kastað til þín þá ýtir þú annað hvort á vinstri örina á takkaborðinu til að kasta til Alex eða hægri örina til að kasta til Júní. Reyndu að ýta ekki á takkana fyrr en þú ert að fá boltann. Þegar leikurinn er búinn færðu auka leiðbeiningar frá rannsakanda. 

Spilaðu eins og í venjulegum leik og ímyndaðu þér að þú ert að spila með hinum í alvöru. Reyndu að sjá hina fyrir þér. Hvernig líta Alex og Júní út? Hvar eru þið að spila? Er gott veður eða slæmt veður?

'''

#instructions2 = '''
#Leikurinn er mjög einfaldur. Þegar einhver kastar boltanum til þín þá velurðu annað hvort töluna «2» á takkaborðinu til að kasta til Júní eða töluna «3» til að kasta til Alex. Þegar leikurinn er búinn færðu auka leiðbeiningar frá rannsakanda.

#Það sem skiptir máli í þessum leik er ekki hvernig þú kastar boltanum, heldur hvernig þú sérð leikinn fyrir þér í huganum. Ímyndaðu þér hvernig hinir spilararnir líta út. Hvernig fólk er þetta? Hvar ertu að spila? Er sumar og sól eða rigning og kalt? Ímyndaðu þér að þú sért að spila þennan leik í alvörunni - hvernig heldurðu að leikurinn væri ef þetta væri alvöru?
#'''


# get subjID
subjDlg = gui.Dlg(title="App Task")
subjDlg.requiredMsg.setVisible(False)
subjDlg.addField('Enter Subject ID:')
subjDlg.addField('Player name:')
resp = subjDlg.show()

print(resp)


if resp==None:
    sys.exit()
else:
    subj_id=subjDlg.data['Enter Subject ID:']
    player_name=subjDlg.data['Player name:']

 

player1_name = "Júní"
player3_name = "Alex"

  
################
# Set up images #
################
paths = [d for d in os.listdir('images') if d[1:3]=='to']
throw={}
for p in paths:
    imgs = [f for f in os.listdir('images/%s' % p) if f.endswith('.bmp')]
    # sort image filenames to get correct sequence of throw steps
    throw[p]= sorted(imgs)
 
################
# Set up window #
################

useFullScreen=True # True
win = visual.Window(monitor="testMonitor", 
                    units="deg", fullscr=useFullScreen, 
                    allowGUI=False, color="#FFFFFF")

################
# Set up stimuli #
################ 

title=visual.TextStim(win,text="Velkomin í «kasta á milli» leikinn!", height=0.8, pos=(0,6),color="#000000")
instrText = visual.TextStim(win, text="",height=0.6, color="#000000", wrapWidth=16)
instrKey = visual.TextStim(win, text="", height=0.6, color="#000000", pos=(0,-5))
instr_p1 = visual.TextStim(win, text="",color="#000000", pos=(-6,3), height=0.6, alignHoriz="left")
instr_p2 = visual.TextStim(win, text="",color="#000000", pos=(-6, 0), height=0.6, alignHoriz="left")
instr_p3 = visual.TextStim(win, text="",color="#000000", pos=(-6, -3), height=0.6, alignHoriz="left")
p1_tick = visual.TextStim(win,text="", color="#000000", pos=(3.5,3.15), alignHoriz="left")
p3_tick = visual.TextStim(win,text="", color="#000000", pos=(3.5,-2.85), alignHoriz="left")

players = visual.ImageStim(win, image='images/start.bmp')

round_fix = visual.TextStim(win, text="", height=1.5, color="#000000")

fixation = visual.TextStim(win, text="+", height=2, color="#000000")

goodbye = visual.TextStim(win,text="",color="#000000")

p1name = visual.TextStim(win,text=player1_name,color="#000000", pos=(-6,2), height=0.5)
p2name = visual.TextStim(win,text=player_name,color="#000000", pos=(0,-5), height=0.5)
p3name = visual.TextStim(win,text=player3_name,color="#000000", pos=(6,2), height=0.5)
ready_screen = visual.TextStim(win, text="Ready.....", height=1.2, color="#000000")



def show_instructions():
    title.setAutoDraw(True)
    instrText.setText(instructions1)
    instrText.setAutoDraw(True)
    win.flip()
    #core.wait(20)
    instrKey.setText("Ýttu á bil til að halda áfram...")
    instrKey.draw()
    win.flip()
    event.waitKeys(keyList=['space'])
    instrText.setAutoDraw(False)
    
    p1_ticker="."
    p3_ticker="."
    p1_ticker_end=120
    p3_ticker_end=425
    
    title.setText('Innskráning í leik')
    instr_p1.setText("Bíð eftir spilara 1")
    instr_p2.setText("Spilari 2: Hæ %s" % player_name)
    instr_p3.setText("Bíð eftir spilara 3")
    instr_p1.setAutoDraw(True)
    instr_p2.setAutoDraw(True)
    instr_p3.setAutoDraw(True)
    p1_tick.setAutoDraw(True)
    p3_tick.setAutoDraw(True)
    win.flip()
    for tick in range(500):
        if tick == p1_ticker_end:
            instr_p1.setText("Spilari 1: Hæ %s" % player1_name)
            p1_tick.setAutoDraw(False)
        elif tick == p3_ticker_end:
            instr_p3.setText("Spilari 3: Hæ %s" % player3_name)
            p3_tick.setAutoDraw(False)
        else:
            if tick % 10 == 0:
                p1_ticker = p1_ticker + "."
                if len(p1_ticker)>6:
                    p1_ticker=""
            if tick % 12 == 0:
                p3_ticker = p3_ticker + "."
                if len(p3_ticker)>6:
                    p3_ticker=""
            if tick < p1_ticker_end:
                p1_tick.setText(p1_ticker)
            if tick < p3_ticker_end:
                p3_tick.setText(p3_ticker)
        win.flip()
    core.wait(2)
    
    title.setAutoDraw(False)
    instr_p1.setAutoDraw(False)
    instr_p2.setAutoDraw(False)
    instr_p3.setAutoDraw(False)
    
def player_names(state=True):
    p1name.setAutoDraw(state)
    p2name.setAutoDraw(state)
    p3name.setAutoDraw(state)

def throw_ball(fromP, toP):
    global trialCnt, holder, rndCnt
    key = "%ito%i" % (fromP,toP)
    
    if toP != 2:
        event.clearEvents('keyboard')

    logging.log(level=logging.DATA, msg="round %i - trial %i - throw: %s - %s" % (round, trialCnt, key, condition))
    
    # Send code to C-pod
    trigger_code = int(str(round)+str(fromP)+str(toP))
    dev.activate_line(bitmask=trigger_code)
    
    
    for s in throw[key]:
        players.setImage('images/%s/%s' % (key,s))
        players.draw()
        win.flip()
        core.wait(0.08)
    
    trialCnt+=1
    rndCnt+=1
    holder=toP


    logging.flush()
    select_throw()

def select_throw():
    global condition
    if holder==2:
        
        logging.log(level=logging.DATA,msg="PLAYER HAS BALL")
        got_ball_time = trialClock.getTime()
        
        choice=[]
        while len(choice)==0 or choice [0] not in ('left','right'):
            core.wait(0.01)
            if trialCnt > maxTrials or trialClock.getTime() > maxTime:
                return
            choice = event.getKeys(keyList=['left','right'])
        if choice[0]=='left':
            throwTo=1
        elif choice[0]=='right':
            throwTo=3
        
        logging.log(level=logging.DATA,msg="PLAYER THROWS TO %i - RT %0.4f" % (throwTo, trialClock.getTime()-got_ball_time))
    else:
        core.wait(random.randint(300,1000)/1000)
        event.clearEvents('keyboard') # Clears input buffer that happens when the NPC is waiting to throw the ball.
    
        if round==2 and rndCnt>8:
            condition="UBALL"
            ft=0.5
        else:
            ft=0.0
        
        throwChoice = random.random() - ft
        if throwChoice < 0.5:
            if holder==1:
                throwTo=3
            else:
                throwTo=1
        else:
            throwTo=2
    
    if trialCnt > maxTrials or trialClock.getTime() > maxTime:
        return
    else:
        throw_ball(holder,throwTo)

# start 

def play_round():
    global rndCnt
    rndCnt=0
    logging.log(level=logging.DATA, msg="Displaying Round %i label" % round)
    round_fix.setText("Umferð %i" % round)
    round_fix.draw()
    win.flip()
    core.wait(2)
    logging.log(level=logging.DATA, msg="Starting Round %i" % round)
    trialClock.reset()
    players.draw()
    player_names(True)
    win.flip()
    core.wait(0.2)
    select_throw()
    player_names(False)
    fixation.draw()
    win.flip()
    core.wait(5)


# ================================

show_instructions()
ready_screen.setText("Þá byrjum við! Ýttu á bil til að hefja leikinn.")
ready_screen.draw()
win.flip()
event.waitKeys(keyList=['space'])

# setup logging #
log_file = logging.LogFile("logs/%s.log" % (subj_id),  level=logging.DATA, filemode="w")


globalClock = core.Clock()
trialClock = core.Clock()
logging.setDefaultClock(globalClock)


logging.log(level=logging.DATA, msg="START")

# 8 sec disdaq (not 8 sec anymore, is this needed?)
fixation.setText("+")
fixation.draw()
win.flip()
core.wait(2)

round=1
play_round()
holder=1
round=2
play_round()

goodbye.setText("Leik lokið!\nTakk fyrir að spila %s." % player_name)
goodbye.draw()
win.flip()
core.wait(7.5)     
logging.log(level=logging.DATA, msg="END")
