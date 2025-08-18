#!/usr/bin/env python3

import random
import subprocess
import optparse
import time
from sys import exit

print("""
███████╗ █████╗ ██╗   ██╗███╗   ██╗
██╔════╝██╔══██╗╚██╗ ██╔╝████╗  ██║
███████╗███████║ ╚████╔╝ ██╔██╗ ██║
╚════██║██╔══██║  ╚██╔╝  ██║╚██╗██║
███████║██║  ██║   ██║   ██║ ╚████║
╚══════╝╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═══╝
███╗   ███╗ █████╗  ██████╗     ██████╗██╗  ██╗ █████╗ ███╗   ██╗ ██████╗ ███████╗██████╗ 
████╗ ████║██╔══██╗██╔════╝    ██╔════╝██║  ██║██╔══██╗████╗  ██║██╔════╝ ██╔════╝██╔══██╗
██╔████╔██║███████║██║         ██║     ███████║███████║██╔██╗ ██║██║  ███╗█████╗  ██████╔╝
██║╚██╔╝██║██╔══██║██║         ██║     ██╔══██║██╔══██║██║╚██╗██║██║   ██║██╔══╝  ██╔══██╗
██║ ╚═╝ ██║██║  ██║╚██████╗    ╚██████╗██║  ██║██║  ██║██║ ╚████║╚██████╔╝███████╗██║  ██║
╚═╝     ╚═╝╚═╝  ╚═╝ ╚═════╝     ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝
                                                                      ~ Powered by Məmmədli Nurlan
                                                                      Email: nurlanmammadli2@gmail.com
                                                                      LinkedIn: https://www.linkedin.com/in/nurlan-məmmədli-b6a55b308/
""")

def get_arguments():
    parser = optparse.OptionParser()
    parser.add_option("-I", "--interface", dest="interface", help="Network interface to change MAC address")
    parser.add_option("-T", "--time", dest="time", help="Change interval (e.g., 1h, 30m, 10s)")
    parser.add_option("-M", "--mac", dest="mac", help="Specific MAC address or 'r' for random")
    return parser.parse_args()

def generate_random_mac():
    """Generate a random valid MAC address"""
    mac = [random.choice("0123456789ABCDEF") for _ in range(12)]
    mac = ''.join(mac)
    return ':'.join([mac[i:i+2] for i in range(0, 12, 2)])

def validate_mac(mac):
    """Validate MAC address format"""
    if len(mac) != 17:
        return False
    parts = mac.split(':')
    if len(parts) != 6:
        return False
    for part in parts:
        if len(part) != 2:
            return False
        try:
            int(part, 16)
        except ValueError:
            return False
    return True

def change_mac(interface, new_mac):
    """Change MAC address of specified interface"""
    try:
        subprocess.run(["ifconfig", interface, "down"], check=True)
        subprocess.run(["ifconfig", interface, "hw", "ether", new_mac], check=True)
        subprocess.run(["ifconfig", interface, "up"], check=True)
        return True
    except subprocess.CalledProcessError:
        return False

def get_current_mac(interface):
    """Get current MAC address of specified interface"""
    try:
        result = subprocess.check_output(["ifconfig", interface], universal_newlines=True)
        mac_line = [line.strip() for line in result.split('\n') if "ether" in line][0]
        return mac_line.split()[1]
    except (IndexError, subprocess.CalledProcessError):
        return None

def parse_time(time_str):
    """Parse time string into seconds"""
    if not time_str:
        return 0
    
    unit = time_str[-1].lower()
    if unit not in ['h', 'm', 's']:
        raise ValueError("Invalid time unit")
    
    try:
        value = int(time_str[:-1])
    except ValueError:
        raise ValueError("Invalid time value")
    
    if unit == 'h':
        return value * 3600
    elif unit == 'm':
        return value * 60
    else:
        return value

def main():
    options, _ = get_arguments()
    
    # Get interface
    if not options.interface:
        options.interface = input("Enter network interface (e.g., eth0, wlan0): ")
    
    # Get MAC address
    if not options.mac:
        options.mac = input("Enter MAC address (or 'r' for random): ")
    
    # Get time interval
    if not options.time:
        options.time = input("Enter change interval (e.g., 1h, 30m, 10s) or leave blank: ")
    
    # Validate and parse time
    try:
        interval = parse_time(options.time) if options.time else 0
    except ValueError as e:
        print(f"Error: {e}")
        exit(1)
    
    # Main logic
    if interval == 0:
        # Single change
        mac = generate_random_mac() if options.mac.lower() == 'r' else options.mac
        
        if not validate_mac(mac):
            print("Error: Invalid MAC address format (should be like 00:11:22:33:44:55)")
            exit(1)
        
        if change_mac(options.interface, mac):
            current_mac = get_current_mac(options.interface)
            if current_mac == mac:
                print(f"Successfully changed MAC address to: {current_mac}")
            else:
                print("Failed to change MAC address")
        else:
            print("Failed to change MAC address - check interface name and permissions")
    else:
        # Periodic changes
        if options.mac.lower() != 'r':
            print("Warning: When using time interval, MAC will be changed randomly")
            confirm = input("Continue? (Y/n): ")
            if confirm.lower() not in ['y', '']:
                exit(0)
        
        print(f"Changing MAC address every {options.time}. Press Ctrl+C to stop.")
        try:
            while True:
                mac = generate_random_mac()
                if change_mac(options.interface, mac):
                    current_mac = get_current_mac(options.interface)
                    if current_mac == mac:
                        print(f"Changed MAC to: {current_mac}")
                    else:
                        print("Failed to change MAC address")
                else:
                    print("Failed to change MAC address - check interface name and permissions")
                
                time.sleep(interval)
        except KeyboardInterrupt:
            print("\nStopped by user")

if __name__ == "__main__":
    main()
