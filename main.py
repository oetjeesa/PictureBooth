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

def GetSelectedBackground():
    while True:
        for i in range(0,len(BackgroundButtons)):
            if BackgroundButtons[i].is_pressed:
                return i
        time.sleep(0.020)


while True:

    MakePicButton.wait_for_press() # Block until the button is pressed

    # Ask & select the background
    os.system('mpg321 -g '+Volume+' welkom.mp3') # Message welcome
    time.sleep(1)

    os.system('mpg321 -g '+Volume+' selecteer.mp3') # Message to ask for picture selection
    for i in range(0,len(BackgroundOptions)):
        time.sleep(0.5)
        os.system('mpg321 -g '+Volume+' '+BackgroundOptions[i]+'.mp3')
    print('% Entering selecting the background routine')
    BackgroundID = GetSelectedBackground()
    print('% Gevonden pin: '+str(BackgroundID))
    os.system('mpg321 -g '+Volume+' geselecteerd.mp3') # Message to tell which one selected
    time.sleep(1)
    os.system('mpg321 -g '+Volume+' '+BackgroundOptions[BackgroundID]+'.mp3')
    backgroundfilename = BackgroundOptions[BackgroundID]+'.jpg'

    # Countdown and take the snapshot
    time.sleep(1)
    os.system('mpg321 -g '+Volume+' poseer.mp3') # Message that countdown starts
    time.sleep(1)
    os.system('mpg321 -g '+Volume+' vijf.mp3') # Message that countdown starts
    time.sleep(1)
    Flash.on()
    os.system('rpicam-still -o snapshot.jpg &') # Make the snapshot
    os.system('mpg321 -g '+Volume+' vier.mp3') # Message that countdown starts
    time.sleep(1)
    os.system('mpg321 -g '+Volume+' drie.mp3') # Message that countdown starts
    time.sleep(1)
    os.system('mpg321 -g '+Volume+' twee.mp3') # Message that countdown starts
    time.sleep(1)
    os.system('mpg321 -g '+Volume+' een.mp3') # Message that countdown starts
    print('% Picture taken, now converting')

    # Wait and convert the pictures
    time.sleep(2)
    os.system('mpg321 -g '+Volume+' wachten.mp3') # Tell the user to wait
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
    os.system('mpg321 -g '+Volume+' klaar.mp3') # Tell user that it is finished
