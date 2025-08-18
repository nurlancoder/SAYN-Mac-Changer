#!/usr/bin/env python3

import random
import subprocess
import optparse
import time
import re
from sys import exit

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def print_banner():
    print(f"""{Colors.HEADER}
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
{Colors.ENDC}{Colors.OKBLUE}
~ Powered by Məmmədli Nurlan
Email: nurlanmammadli2@gmail.com
LinkedIn: https://www.linkedin.com/in/nurlan-məmmədli-b6a55b308/
{Colors.ENDC}""")

def get_arguments():
    parser = optparse.OptionParser()
    parser.add_option("-I", "--interface", dest="interface", help="Network interface to change MAC address (e.g., eth0, wlan0)")
    parser.add_option("-T", "--time", dest="time", help="Change interval (e.g., 1h, 30m, 10s)")
    parser.add_option("-M", "--mac", dest="mac", help="Specific MAC address or 'r' for random")
    return parser.parse_args()

def generate_random_mac():
    """Generate a random valid MAC address"""
    mac = [random.choice("0123456789ABCDEF") for _ in range(12)]
    mac = ''.join(mac)
    return ':'.join([mac[i:i+2] for i in range(0, 12, 2)]).upper()

def validate_mac(mac):
    """Validate MAC address format"""
    return bool(re.match(r'^([0-9A-Fa-f]{2}[:]){5}([0-9A-Fa-f]{2})$', mac))

def change_mac(interface, new_mac):
    """Change MAC address of specified interface"""
    try:
        # Check if interface exists
        if not interface_exists(interface):
            print(f"{Colors.FAIL}Error: Interface {interface} does not exist{Colors.ENDC}")
            return False
            
        subprocess.run(["ifconfig", interface, "down"], check=True, stderr=subprocess.PIPE)
        subprocess.run(["ifconfig", interface, "hw", "ether", new_mac], check=True, stderr=subprocess.PIPE)
        subprocess.run(["ifconfig", interface, "up"], check=True, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError as e:
        print(f"{Colors.FAIL}Error: Failed to change MAC address - {e.stderr.decode().strip()}{Colors.ENDC}")
        return False

def interface_exists(interface):
    """Check if network interface exists"""
    try:
        subprocess.run(["ifconfig", interface], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError:
        return False

def get_current_mac(interface):
    """Get current MAC address of specified interface"""
    try:
        result = subprocess.check_output(["ifconfig", interface], universal_newlines=True, stderr=subprocess.PIPE)
        mac_line = [line.strip() for line in result.split('\n') if "ether" in line.lower()]
        if mac_line:
            return mac_line[0].split()[1]
        return None
    except subprocess.CalledProcessError as e:
        print(f"{Colors.FAIL}Error: {e.stderr.decode().strip()}{Colors.ENDC}")
        return None

def parse_time(time_str):
    """Parse time string into seconds"""
    if not time_str:
        return 0
    
    if not re.match(r'^\d+[hms]$', time_str.lower()):
        raise ValueError("Invalid time format. Use format like 1h, 30m, 10s")
    
    unit = time_str[-1].lower()
    try:
        value = int(time_str[:-1])
    except ValueError:
        raise ValueError("Invalid time value")
    
    if unit == 'h':
        return value * 3600
    elif unit == 'm':
        return value * 60
    else:  # seconds
        return value

def print_status(message, success=True):
    """Print status message with appropriate color"""
    if success:
        print(f"{Colors.OKGREEN}[+] {message}{Colors.ENDC}")
    else:
        print(f"{Colors.FAIL}[-] {message}{Colors.ENDC}")

def main():
    print_banner()
    options, _ = get_arguments()
    
    # Get interface
    if not options.interface:
        options.interface = input(f"{Colors.OKBLUE}Enter network interface (e.g., eth0, wlan0): {Colors.ENDC}").strip()
    
    # Verify interface exists
    if not interface_exists(options.interface):
        print_status(f"Interface {options.interface} not found", success=False)
        exit(1)
    
    # Get MAC address
    if not options.mac:
        options.mac = input(f"{Colors.OKBLUE}Enter MAC address (or 'r' for random): {Colors.ENDC}").strip()
    
    # Get time interval
    if not options.time:
        options.time = input(f"{Colors.OKBLUE}Enter change interval (e.g., 1h, 30m, 10s) or leave blank: {Colors.ENDC}").strip()
    
    # Validate and parse time
    try:
        interval = parse_time(options.time) if options.time else 0
    except ValueError as e:
        print_status(str(e), success=False)
        exit(1)
    
    # Main logic
    if interval == 0:
        # Single change
        mac = generate_random_mac() if options.mac.lower() == 'r' else options.mac
        
        if not validate_mac(mac):
            print_status("Invalid MAC address format (should be like 00:11:22:33:44:55)", success=False)
            exit(1)
        
        current_mac = get_current_mac(options.interface)
        print_status(f"Current MAC: {current_mac}" if current_mac else "Could not determine current MAC")
        
        if change_mac(options.interface, mac):
            new_mac = get_current_mac(options.interface)
            if new_mac and new_mac.lower() == mac.lower():
                print_status(f"Successfully changed MAC address to: {new_mac}")
            else:
                print_status("Failed to verify MAC address change", success=False)
        else:
            print_status("Failed to change MAC address", success=False)
    else:
        # Periodic changes
        if options.mac.lower() != 'r':
            print(f"{Colors.WARNING}Warning: When using time interval, MAC will be changed randomly{Colors.ENDC}")
            confirm = input(f"{Colors.OKBLUE}Continue? (Y/n): {Colors.ENDC}").strip().lower()
            if confirm not in ['y', '']:
                exit(0)
        
        print_status(f"Changing MAC address every {options.time}. Press Ctrl+C to stop.")
        try:
            while True:
                mac = generate_random_mac()
                if change_mac(options.interface, mac):
                    current_mac = get_current_mac(options.interface)
                    if current_mac and current_mac.lower() == mac.lower():
                        print_status(f"Changed MAC to: {current_mac}")
                    else:
                        print_status("Failed to verify MAC address change", success=False)
                else:
                    print_status("Failed to change MAC address", success=False)
                
                time.sleep(interval)
        except KeyboardInterrupt:
            print(f"\n{Colors.OKBLUE}Stopped by user{Colors.ENDC}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"{Colors.FAIL}Unexpected error: {str(e)}{Colors.ENDC}")
        exit(1)
