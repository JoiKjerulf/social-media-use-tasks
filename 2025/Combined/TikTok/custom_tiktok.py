
from psychopy import visual, core, constants, event, data
from psychopy.hardware import keyboard

import sys
import pyxid2
import time
import random


def play_movie(filepath):


    # create a new movie stimulus instance
    mov = visual.MovieStim(
        win,
        filepath,    # path to video file
        size=(256, 256),
        flipVert=False,
        flipHoriz=False,
        loop=False,
        noAudio=False,
        volume=0.1,
        autoStart=True)

    # print some information about the movie
    print('orig movie size={}'.format(mov.frameSize))
    print('orig movie duration={}'.format(mov.duration))

    max_width = 0.9*win.size[0]
    max_height = 0.9*win.size[1]
    
    width_over_height = mov.frameSize[0]/mov.frameSize[1]

    video_height = max_height
    video_width = video_height*width_over_height

    if video_width > max_width:
        video_width = max_width
        video_height = video_width/width_over_height


    mov.size = [video_width, video_height]




    return_value = 'loop'

    # main loop, exit when the status is finished
    while not mov.isFinished:
        # draw the movie
        mov.draw()

        # flip buffers so they appear on the window
        win.flip()

        # process keyboard input
        if kb.getKeys(['escape']):   # quit
            #dev.activate_line(bitmask=175) This code gets sent already when the while loop that calls this finishes, either by pressing esc here or by timing out 
            return_value = None
            break

        elif kb.getKeys('left'):
            dev.activate_line(bitmask=173)
            return_value = 'prev'
            break
        elif kb.getKeys('right'):
            dev.activate_line(bitmask=174)
            return_value = 'next'
            break


    # stop the movie, this frees resources too
    mov.unload()  # unloads when `mov.status == constants.FINISHED`
    return return_value



# get a list of all attached XID devices
devices = pyxid2.get_xid_devices()

try:
    dev = devices[0]
except IndexError:
    print("No XID devices found. Please connect a C-pod device.")
    sys.exit()

print(dev)
dev.reset_base_timer()
dev.reset_rt_timer()
dev.set_pulse_duration(100)
dev.clear_response_queue()



# window to present the video
#win = visual.Window((1280,720), fullscr=False)
win = visual.Window(fullscr=True)

# keyboard to listen for keys
kb = keyboard.Keyboard()


instrText = "Notaðu örvatakkana til hægri og vinstri til að flakka á milli myndbanda.\nÝttu á bil til að byrja."
instr = visual.TextStim(win, instrText, pos=(0.0, 0.0))

a = list

conds      = data.importConditions('video_trials.xlsx')
video_list = [row['video_file'] for row in conds]


print(video_list)

random.shuffle(video_list)

print(video_list)

instr.draw()

# flip buffers so they appear on the window
win.flip()

event.waitKeys(keyList=['space'])

current_index = 0
current_video = video_list[current_index]

session_duration = 180
start_time = time.time()


dev.activate_line(bitmask=170)

while (time.time() - start_time) < session_duration:
    output = play_movie(current_video)

    if output == 'next':
        if current_index < len(video_list) - 1:
            current_index += 1
        else:
            current_index = 0

    elif output == 'prev':
        if current_index != 0:
            current_index -= 1
        else:
            current_index = len(video_list) - 1

    elif output == 'loop':
        current_index = current_index
    
    elif output is None:
        break

    current_video = video_list[current_index]

dev.activate_line(bitmask=175)

outro_text = "Tíminn er búinn!\nÝttu á bil til að hætta"
outro = visual.TextStim(win, outro_text, pos=(0.0, 0.0))
outro.draw()
win.flip()
event.waitKeys(keyList=['space'])

# clean up and exit
win.close()
core.quit()