import time
import os
from datetime import datetime
from gpiozero import Button, OutputDevice

#########################################
# CONFIG
#########################################
Volume = str(15) # Volume of messages from 0 - 100
MakePicPin = 3 # Pin on which detection of new picture is
FlashPin = 4 # Pin to enable the flash lights
BackgroundPins = [6, 13, 19, 26] # Pins for background
BackgroundOptions = ['1kerst', '2strand', '3harrypotter', '4leeuwen']
SoundDir = 'sounds' # Folder holding the .mp3 voice prompts
ImageDir = 'images' # Folder holding the background images
# Note externally numbers are from 1,...
# Internally it ranges from 0,...

#########################################
# MAIN
#########################################

# Set up the GPIO devices. Buttons use the internal pull-up by default and
# bounce_time handles the rebounce, so no manual debounce timing is needed.
MakePicButton = Button(MakePicPin, pull_up=True, bounce_time=0.2)
BackgroundButtons = [Button(pin, pull_up=True, bounce_time=0.3) for pin in BackgroundPins]
Flash = OutputDevice(FlashPin, initial_value=False)

def Play(name):
    os.system('mpg321 -g '+Volume+' '+SoundDir+'/'+name+'.mp3') # Play a voice prompt

def GetSelectedBackground():
    while True:
        for i in range(0,len(BackgroundButtons)):
            if BackgroundButtons[i].is_pressed:
                return i
        time.sleep(0.020)


while True:

    MakePicButton.wait_for_press() # Block until the button is pressed

    # Ask & select the background
    Play('welkom') # Message welcome
    time.sleep(1)

    Play('selecteer') # Message to ask for picture selection
    for i in range(0,len(BackgroundOptions)):
        time.sleep(0.5)
        Play(BackgroundOptions[i])
    print('% Entering selecting the background routine')
    BackgroundID = GetSelectedBackground()
    print('% Gevonden pin: '+str(BackgroundID))
    Play('geselecteerd') # Message to tell which one selected
    time.sleep(1)
    Play(BackgroundOptions[BackgroundID])
    backgroundfilename = ImageDir+'/'+BackgroundOptions[BackgroundID]+'.jpg'

    # Countdown and take the snapshot
    time.sleep(1)
    Play('poseer') # Message that countdown starts
    time.sleep(1)
    Play('vijf') # Countdown: five
    time.sleep(1)
    Flash.on()
    os.system('rpicam-still -o snapshot.jpg &') # Make the snapshot
    Play('vier') # Countdown: four
    time.sleep(1)
    Play('drie') # Countdown: three
    time.sleep(1)
    Play('twee') # Countdown: two
    time.sleep(1)
    Play('een') # Countdown: one
    print('% Picture taken, now converting')

    # Wait and convert the pictures
    time.sleep(2)
    Play('wachten') # Tell the user to wait
    Flash.off()
    os.system('convert snapshot.jpg -resize 2400x1600 -crop 1800x1600+120+0 snapshot2.jpg')
    #os.system('convert snapshot2.jpg -fuzz 40% -transparent \'90af61\' snapshot_green_removed.png') # Remove the green background with image magick
    os.system('convert snapshot2.jpg -fuzz 20% -transparent green snapshot_green_removed.png') # Remove the green background with image magick
    outputfilename = 'snapshot_'+datetime.now().strftime("%Y%m%d_%H%M%S")+'.jpg'
    os.system('convert -composite '+backgroundfilename+' snapshot_green_removed.png -geometry +300 '+outputfilename) # Overlay on top of selected background
    print('% Converting ended, now printing')

    # Print picture and inform ready
    #os.system('lp -d Canon_CP910_ipp '+outputfilename) # Print the picture with cups
    time.sleep(30)
    Play('klaar') # Tell user that it is finished
