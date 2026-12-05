import pyaudio
import numpy as np
import pixel_ring
import speech_recognition as sr
import time
import threading

# Configuration
CHUNK = 1024  # Samples per buffer
FORMAT = pyaudio.paInt16  # Audio format (16-bit integers)
CHANNELS = 1  # Mono audio
RATE = 16000  # Sample rate (samples per second)

# Color dictionary mapping words to RGB values
COLOR_MAP = {
    "red": (255, 0, 0),
    "green": (0, 255, 0),
    "blue": (0, 0, 255),
    "yellow": (255, 255, 0),
    "purple": (128, 0, 128),
    "orange": (255, 165, 0),
    "white": (255, 255, 255),
    "pink": (255, 192, 203),
    "cyan": (0, 255, 255),
    "off": (0, 0, 0)
}

# Initialize Pixel Ring
ring = pixel_ring.PixelRing()

# Global variables for control
blinking = False
spinning = False
effect_thread = None
current_color = (0, 0, 255)  # Default blue

def blink_lights(color_rgb, interval=0.5):
    """Function to make lights blink in the specified color indefinitely
    
    Args:
        color_rgb: Tuple containing (r, g, b) values
        interval: Time between on and off in seconds
    """
    global blinking
    
    r, g, b = color_rgb
    blinking = True
    
    print(f"Blinking {r},{g},{b} continuously (say 'stop' to stop)")
    
    while blinking:
        ring.set_color(r=r, g=g, b=b)
        time.sleep(interval)
        ring.off()
        time.sleep(interval)
    
    # Ensure lights are on when done blinking
    r, g, b = current_color
    ring.set_color(r=r, g=g, b=b)

def blink_all_lights(interval=0.5):
    """Function to make all lights blink through different colors indefinitely
    
    Args:
        interval: Time between color changes in seconds
    """
    global blinking
    
    colors = list(COLOR_MAP.values())
    blinking = True
    
    print(f"Blinking all colors continuously (say 'stop' to stop)")
    
    while blinking:
        for color in colors:
            if not blinking:
                break
                
            r, g, b = color
            if color != (0, 0, 0):  # Skip the "off" color
                ring.set_color(r=r, g=g, b=b)
                time.sleep(interval)
                ring.off()
                time.sleep(interval/2)
    
    # Ensure lights are back to current color when done
    r, g, b = current_color
    ring.set_color(r=r, g=g, b=b)

def spin_lights(color_rgb, speed=0.1):
    """Function to make lights spin around the ring
    
    Args:
        color_rgb: Tuple containing (r, g, b) values
        speed: Time between position updates in seconds
    """
    global spinning
    
    r, g, b = color_rgb
    spinning = True
    
    print(f"Spinning lights continuously (say 'stop' to stop)")
    
    # Assume the pixel_ring library can control individual LEDs
    # If not, this might need adaptation based on your specific hardware
    try:
        while spinning:
            # Most pixel rings have 12 LEDs, so we'll use that assumption
            # If your ring has a different number, adjust accordingly
            for i in range(12):
                if not spinning:
                    break
                
                # Set all LEDs to off
                ring.off()
                
                # Turn on just one LED and move it around the ring
                # Note: The exact method depends on your hardware's API
                # This is a simplified example that may need adaptation
                ring.set_pixel(i, r, g, b)
                ring.show()
                time.sleep(speed)
    
    except AttributeError:
        # Fallback if individual LED control is not available
        print("Individual LED control not available, using alternative spinning effect")
        while spinning:
            # Alternative spinning effect using what's available
            ring.set_color(r=r, g=g, b=b)
            time.sleep(speed)
            ring.off()
            time.sleep(speed/2)
    
    # Ensure lights are back to current color when done
    r, g, b = current_color
    ring.set_color(r=r, g=g, b=b)

def start_blinking(color_rgb):
    """Start blinking in a separate thread"""
    global blinking, spinning, effect_thread
    
    # Stop any existing effects
    stop_effects()
    
    # Start new blinking thread
    effect_thread = threading.Thread(target=blink_lights, args=(color_rgb,))
    effect_thread.daemon = True
    effect_thread.start()

def start_all_lights_blinking():
    """Start blinking all colors in a separate thread"""
    global blinking, spinning, effect_thread
    
    # Stop any existing effects
    stop_effects()
    
    # Start new blinking thread
    effect_thread = threading.Thread(target=blink_all_lights)
    effect_thread.daemon = True
    effect_thread.start()

def start_spinning(color_rgb):
    """Start spinning lights in a separate thread"""
    global blinking, spinning, effect_thread
    
    # Stop any existing effects
    stop_effects()
    
    # Start new spinning thread
    effect_thread = threading.Thread(target=spin_lights, args=(color_rgb,))
    effect_thread.daemon = True
    effect_thread.start()

def stop_effects():
    """Stop all light effects"""
    global blinking, spinning, effect_thread
    
    blinking = False
    spinning = False
    
    if effect_thread and effect_thread.is_alive():
        effect_thread.join(timeout=1)

def recognize_color_command():
    """Function to listen for a command and control the pixel ring"""
    global current_color
    recognizer = sr.Recognizer()
    
    with sr.Microphone(sample_rate=RATE) as source:
        print("Say a command (color name, 'blink', 'blink all', 'spin', 'stop')...")
        recognizer.adjust_for_ambient_noise(source)
        
        try:
            audio = recognizer.listen(source, timeout=5)
            text = recognizer.recognize_google(audio).lower()
            print(f"Detected: {text}")
            
            # Check for stop command
            if "stop" in text:
                print("Stopping all effects")
                stop_effects()
                return
            
            # Handle the "spin" command
            if "spin" in text:
                # Check if a specific color was mentioned
                for color_name in COLOR_MAP.keys():
                    if color_name in text:
                        print(f"Spinning {color_name} lights")
                        current_color = COLOR_MAP[color_name]
                        start_spinning(current_color)
                        return
                
                # No color specified, use current color
                print(f"Spinning with current color")
                start_spinning(current_color)
                return
            
            # Handle the "blink all" command
            if "blink all" in text or "blink all lights" in text:
                print("Blinking all lights in different colors")
                start_all_lights_blinking()
                return
            
            # Handle the "blink" command (without color) to blink current color
            if text == "blink":
                print(f"Blinking with current color")
                start_blinking(current_color)
                return
            
            # Check for "blink [color]" command
            if "blink" in text:
                for color_name in COLOR_MAP.keys():
                    if color_name in text:
                        print(f"Blinking {color_name}")
                        current_color = COLOR_MAP[color_name]
                        start_blinking(current_color)
                        return
            
            # Regular color setting
            for color_name in COLOR_MAP.keys():
                if color_name in text:
                    print(f"Setting color to {color_name}")
                    stop_effects()  # Stop any effects
                    current_color = COLOR_MAP[color_name]
                    r, g, b = current_color
                    ring.set_color(r=r, g=g, b=b)
                    return
                    
            print("Command not recognized. Try again.")
            
        except sr.WaitTimeoutError:
            print("No speech detected")
        except sr.UnknownValueError:
            print("Could not understand audio")
        except sr.RequestError as e:
            print(f"Could not request results; {e}")

def main():
    global current_color
    print("Voice-activated LED control system")
    print(f"Available colors: {', '.join(COLOR_MAP.keys())}")
    print("Commands:")
    print("  - [color name]: Set solid color")
    print("  - 'blink': Blink current color")
    print("  - 'blink [color]': Blink specific color")
    print("  - 'blink all': Cycle through all colors")
    print("  - 'spin': Spin lights with current color")
    print("  - 'spin [color]': Spin lights with specific color")
    print("  - 'stop': Stop any effect")
    
    # Set initial color
    r, g, b = current_color
    ring.set_color(r=r, g=g, b=b)
    
    try:
        while True:
            recognize_color_command()
            time.sleep(0.5)  # Short pause between recognition attempts
            
    except KeyboardInterrupt:
        print("Stopping...")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        # Clean up
        stop_effects()
        ring.off()

if __name__ == "__main__":
    main()