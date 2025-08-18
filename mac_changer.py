#!/usr/bin/env python3

import random
import subprocess
import optparse
import time
import re
import os
import sys
import signal
import json
from datetime import datetime
from pathlib import Path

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
    CYAN = '\033[96m'

class MACChanger:
    def __init__(self):
        self.original_mac = {}
        self.config_file = Path.home() / '.sayn_mac_config.json'
        self.log_file = Path.home() / '.sayn_mac_log.json'
        self.running = True
        self.setup_signal_handlers()
        
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        print(f"\n{Colors.WARNING}[!] Graceful shutdown initiated...{Colors.ENDC}")
        self.running = False
        self.restore_original_mac()
        sys.exit(0)

    def print_banner(self):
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
~ Powered by Məmmədli Nurlan (Enhanced Version)
Email: nurlanmammadli2@gmail.com
LinkedIn: https://www.linkedin.com/in/nurlan-məmmədli-b6a55b308/
{Colors.ENDC}{Colors.CYAN}
Enhanced Features: Backup/Restore • Logging • Auto-Detection • Vendor Spoofing
{Colors.ENDC}""")

    def get_arguments(self):
        parser = optparse.OptionParser(
            usage="Usage: %prog [options]",
            description="Enhanced MAC Address Changer with advanced features"
        )
        parser.add_option("-I", "--interface", dest="interface", 
                         help="Network interface to change MAC address (e.g., eth0, wlan0)")
        parser.add_option("-T", "--time", dest="time", 
                         help="Change interval (e.g., 1h, 30m, 10s)")
        parser.add_option("-M", "--mac", dest="mac", 
                         help="Specific MAC address, 'r' for random, or vendor prefix (e.g., 'apple', 'samsung')")
        parser.add_option("-R", "--restore", dest="restore", action="store_true",
                         help="Restore original MAC address")
        parser.add_option("-L", "--list", dest="list_interfaces", action="store_true",
                         help="List all available network interfaces")
        parser.add_option("-S", "--status", dest="status", action="store_true",
                         help="Show current MAC address status")
        parser.add_option("-V", "--verbose", dest="verbose", action="store_true",
                         help="Enable verbose logging")
        return parser.parse_args()

    def get_vendor_prefixes(self):
        """Common vendor MAC prefixes for realistic spoofing"""
        return {
            'apple': ['00:1B:63', '00:1F:F3', '00:23:DF', '3C:15:C2', '4C:32:75'],
            'samsung': ['00:12:FB', '00:15:B9', '00:16:6C', '88:32:9B', 'E8:50:8B'],
            'dell': ['00:14:22', '00:1A:A0', '00:21:70', '18:03:73', '74:86:7A'],
            'hp': ['00:1F:29', '00:21:5A', '00:23:7D', '3C:52:82', '98:90:96'],
            'cisco': ['00:01:42', '00:01:43', '00:01:96', '00:01:97', '00:02:16'],
            'intel': ['00:02:B3', '00:03:47', '00:04:23', '00:07:E9', '00:0E:0C'],
            'microsoft': ['00:50:F2', '7C:1E:52', '00:0D:3A', '00:15:5D', '00:17:FA'],
            'google': ['00:1A:11', '00:21:6A', '54:26:96', '74:DA:38', 'F4:F5:D8']
        }

    def generate_random_mac(self, vendor=None):
        """Generate a random valid MAC address with optional vendor prefix"""
        if vendor:
            vendor_prefixes = self.get_vendor_prefixes()
            if vendor.lower() in vendor_prefixes:
                prefix = random.choice(vendor_prefixes[vendor.lower()])
                # Generate random last 3 octets
                suffix = [random.choice("0123456789ABCDEF") for _ in range(6)]
                suffix = ''.join(suffix)
                mac = prefix + ':' + ':'.join([suffix[i:i+2] for i in range(0, 6, 2)])
                return mac.upper()
        
        # Generate completely random MAC
        mac = [random.choice("0123456789ABCDEF") for _ in range(12)]
        mac = ''.join(mac)
        # Ensure first octet is even (unicast) and locally administered
        mac = '02' + mac[2:]
        return ':'.join([mac[i:i+2] for i in range(0, 12, 2)]).upper()

    def validate_mac(self, mac):
        """Validate MAC address format"""
        return bool(re.match(r'^([0-9A-Fa-f]{2}[:]){5}([0-9A-Fa-f]{2})$', mac))

    def list_interfaces(self):
        """List all available network interfaces"""
        try:
            # Try multiple methods to get interfaces
            interfaces = []
            
            # Method 1: ip command
            try:
                result = subprocess.check_output(["ip", "link", "show"], 
                                               universal_newlines=True, stderr=subprocess.PIPE)
                for line in result.split('\n'):
                    if re.search(r'^\d+:', line):
                        interface = line.split(':')[1].strip()
                        if interface != 'lo':  # Skip loopback
                            interfaces.append(interface)
            except (subprocess.CalledProcessError, FileNotFoundError):
                pass
            
            # Method 2: ifconfig command
            if not interfaces:
                try:
                    result = subprocess.check_output(["ifconfig"], 
                                                   universal_newlines=True, stderr=subprocess.PIPE)
                    interfaces = re.findall(r'^(\w+):', result, re.MULTILINE)
                    interfaces = [i for i in interfaces if i != 'lo']
                except (subprocess.CalledProcessError, FileNotFoundError):
                    pass
            
            # Method 3: /sys/class/net directory
            if not interfaces:
                net_dir = Path('/sys/class/net')
                if net_dir.exists():
                    interfaces = [f.name for f in net_dir.iterdir() 
                                if f.is_dir() and f.name != 'lo']
            
            return interfaces
        except Exception as e:
            self.print_status(f"Error listing interfaces: {str(e)}", success=False)
            return []

    def interface_exists(self, interface):
        """Check if network interface exists"""
        try:
            subprocess.run(["ifconfig", interface], check=True, 
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return True
        except subprocess.CalledProcessError:
            return False

    def get_current_mac(self, interface):
        """Get current MAC address of specified interface"""
        try:
            # Try ifconfig first
            result = subprocess.check_output(["ifconfig", interface], 
                                           universal_newlines=True, stderr=subprocess.PIPE)
            mac_line = [line.strip() for line in result.split('\n') if "ether" in line.lower()]
            if mac_line:
                return mac_line[0].split()[1].upper()
            
            # Fallback to ip command
            result = subprocess.check_output(["ip", "link", "show", interface], 
                                           universal_newlines=True, stderr=subprocess.PIPE)
            mac_match = re.search(r'link/ether ([0-9a-f:]{17})', result.lower())
            if mac_match:
                return mac_match.group(1).upper()
                
            return None
        except subprocess.CalledProcessError as e:
            self.print_status(f"Error getting MAC: {e.stderr.decode().strip()}", success=False)
            return None

    def backup_original_mac(self, interface):
        """Backup original MAC address before changing"""
        if interface not in self.original_mac:
            original = self.get_current_mac(interface)
            if original:
                self.original_mac[interface] = original
                self.save_config()
                self.print_status(f"Original MAC backed up: {original}")

    def restore_original_mac(self):
        """Restore original MAC addresses for all interfaces"""
        if not self.original_mac:
            self.load_config()
        
        for interface, original_mac in self.original_mac.items():
            if self.interface_exists(interface):
                if self.change_mac(interface, original_mac, restore=True):
                    self.print_status(f"Restored original MAC for {interface}: {original_mac}")
                else:
                    self.print_status(f"Failed to restore MAC for {interface}", success=False)

    def change_mac(self, interface, new_mac, restore=False):
        """Change MAC address of specified interface with enhanced error handling"""
        try:
            if not self.interface_exists(interface):
                self.print_status(f"Interface {interface} does not exist", success=False)
                return False
            
            # Backup original MAC before first change
            if not restore:
                self.backup_original_mac(interface)
            
            # Get current MAC for comparison
            current_mac = self.get_current_mac(interface)
            
            # Check if already set to desired MAC
            if current_mac and current_mac.upper() == new_mac.upper():
                self.print_status(f"MAC already set to {new_mac}")
                return True
            
            # Change MAC address with multiple methods
            success = False
            
            # Method 1: ifconfig (traditional)
            try:
                subprocess.run(["ifconfig", interface, "down"], check=True, 
                             stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                subprocess.run(["ifconfig", interface, "hw", "ether", new_mac], 
                             check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                subprocess.run(["ifconfig", interface, "up"], check=True, 
                             stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                success = True
            except subprocess.CalledProcessError:
                # Method 2: ip command (modern)
                try:
                    subprocess.run(["ip", "link", "set", interface, "down"], 
                                 check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                    subprocess.run(["ip", "link", "set", "dev", interface, "address", new_mac], 
                                 check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                    subprocess.run(["ip", "link", "set", interface, "up"], 
                                 check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                    success = True
                except subprocess.CalledProcessError:
                    # Method 3: macchanger tool (if available)
                    try:
                        subprocess.run(["macchanger", "-m", new_mac, interface], 
                                     check=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
                        success = True
                    except (subprocess.CalledProcessError, FileNotFoundError):
                        pass
            
            if success:
                # Wait for interface to come up and verify change
                time.sleep(2)
                actual_mac = self.get_current_mac(interface)
                if actual_mac and actual_mac.upper() == new_mac.upper():
                    self.log_change(interface, current_mac, new_mac, restore)
                    return True
                else:
                    self.print_status(f"MAC change verification failed", success=False)
                    return False
            else:
                self.print_status(f"All MAC change methods failed", success=False)
                return False
                
        except Exception as e:
            self.print_status(f"Unexpected error: {str(e)}", success=False)
            return False

    def parse_time(self, time_str):
        """Parse time string into seconds with enhanced validation"""
        if not time_str:
            return 0
        
        # Support multiple formats
        patterns = [
            (r'^(\d+)h$', 3600),     # hours
            (r'^(\d+)m$', 60),       # minutes  
            (r'^(\d+)s$', 1),        # seconds
            (r'^(\d+)$', 60),        # default to minutes if no unit
        ]
        
        time_str = time_str.lower().strip()
        
        for pattern, multiplier in patterns:
            match = re.match(pattern, time_str)
            if match:
                value = int(match.group(1))
                if value <= 0:
                    raise ValueError("Time value must be positive")
                if value * multiplier > 86400:  # Max 24 hours
                    raise ValueError("Maximum interval is 24 hours")
                return value * multiplier
        
        raise ValueError("Invalid time format. Use: 1h, 30m, 10s, or just number for minutes")

    def save_config(self):
        """Save configuration to file"""
        try:
            config = {
                'original_mac': self.original_mac,
                'last_updated': datetime.now().isoformat()
            }
            with open(self.config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            self.print_status(f"Warning: Could not save config: {str(e)}", success=False)

    def load_config(self):
        """Load configuration from file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    config = json.load(f)
                    self.original_mac = config.get('original_mac', {})
        except Exception as e:
            self.print_status(f"Warning: Could not load config: {str(e)}", success=False)

    def log_change(self, interface, old_mac, new_mac, restore=False):
        """Log MAC address changes"""
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'interface': interface,
                'old_mac': old_mac,
                'new_mac': new_mac,
                'action': 'restore' if restore else 'change'
            }
            
            logs = []
            if self.log_file.exists():
                try:
                    with open(self.log_file, 'r') as f:
                        logs = json.load(f)
                except:
                    logs = []
            
            logs.append(log_entry)
            # Keep only last 100 entries
            logs = logs[-100:]
            
            with open(self.log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            self.print_status(f"Warning: Could not log change: {str(e)}", success=False)

    def print_status(self, message, success=True, verbose=False):
        """Print status message with appropriate color and optional verbose mode"""
        if verbose and not hasattr(self, 'verbose_mode'):
            return
            
        timestamp = datetime.now().strftime("%H:%M:%S")
        if success:
            print(f"{Colors.OKGREEN}[{timestamp}] [+] {message}{Colors.ENDC}")
        else:
            print(f"{Colors.FAIL}[{timestamp}] [-] {message}{Colors.ENDC}")

    def check_permissions(self):
        """Check if running with proper permissions"""
        if os.geteuid() != 0:
            self.print_status("This script requires root privileges", success=False)
            self.print_status("Please run with: sudo python3 mac_changer.py", success=False)
            return False
        return True

    def auto_detect_interface(self):
        """Auto-detect the most likely interface to use"""
        interfaces = self.list_interfaces()
        
        # Priority order: wireless first, then ethernet
        priority_patterns = [r'^wl', r'^wlan', r'^eth', r'^en']
        
        for pattern in priority_patterns:
            for interface in interfaces:
                if re.match(pattern, interface):
                    return interface
        
        # Return first available interface if no pattern matches
        return interfaces[0] if interfaces else None

    def show_interface_status(self):
        """Show detailed status of all interfaces"""
        interfaces = self.list_interfaces()
        if not interfaces:
            self.print_status("No network interfaces found", success=False)
            return
        
        print(f"\n{Colors.HEADER}=== Network Interface Status ==={Colors.ENDC}")
        for interface in interfaces:
            current_mac = self.get_current_mac(interface)
            original_mac = self.original_mac.get(interface, "Not backed up")
            
            print(f"{Colors.OKBLUE}Interface: {interface}{Colors.ENDC}")
            print(f"  Current MAC:  {current_mac}")
            print(f"  Original MAC: {original_mac}")
            
            # Check if interface is up
            try:
                result = subprocess.check_output(["ip", "link", "show", interface], 
                                               universal_newlines=True, stderr=subprocess.PIPE)
                status = "UP" if "state UP" in result else "DOWN"
                print(f"  Status: {status}")
            except:
                print(f"  Status: Unknown")
            print()

    def interactive_mode(self):
        """Enhanced interactive mode with better UX"""
        print(f"\n{Colors.HEADER}=== Interactive Mode ==={Colors.ENDC}")
        
        # Auto-detect or list interfaces
        interfaces = self.list_interfaces()
        if not interfaces:
            self.print_status("No network interfaces found", success=False)
            return None, None, None
        
        print(f"{Colors.OKBLUE}Available interfaces:{Colors.ENDC}")
        for i, interface in enumerate(interfaces, 1):
            current_mac = self.get_current_mac(interface)
            print(f"  {i}. {interface} ({current_mac})")
        
        # Interface selection
        while True:
            choice = input(f"{Colors.OKBLUE}Select interface (1-{len(interfaces)}) or enter name: {Colors.ENDC}").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(interfaces):
                interface = interfaces[int(choice) - 1]
                break
            elif choice in interfaces:
                interface = choice
                break
            else:
                print(f"{Colors.WARNING}Invalid choice. Try again.{Colors.ENDC}")
        
        # MAC address selection
        print(f"\n{Colors.OKBLUE}MAC Address Options:{Colors.ENDC}")
        print("  1. Random MAC address")
        print("  2. Specific MAC address")
        print("  3. Vendor-specific MAC (Apple, Samsung, etc.)")
        
        mac_choice = input(f"{Colors.OKBLUE}Select option (1-3): {Colors.ENDC}").strip()
        
        if mac_choice == '1':
            mac = 'r'
        elif mac_choice == '2':
            mac = input(f"{Colors.OKBLUE}Enter MAC address (XX:XX:XX:XX:XX:XX): {Colors.ENDC}").strip()
        elif mac_choice == '3':
            vendors = list(self.get_vendor_prefixes().keys())
            print(f"{Colors.OKBLUE}Available vendors: {', '.join(vendors)}{Colors.ENDC}")
            vendor = input(f"{Colors.OKBLUE}Enter vendor name: {Colors.ENDC}").strip().lower()
            if vendor in vendors:
                mac = vendor
            else:
                print(f"{Colors.WARNING}Unknown vendor, using random MAC{Colors.ENDC}")
                mac = 'r'
        else:
            mac = 'r'
        
        # Time interval
        time_interval = input(f"{Colors.OKBLUE}Enter change interval (e.g., 1h, 30m, 10s) or leave blank for one-time change: {Colors.ENDC}").strip()
        
        return interface, mac, time_interval

    def run(self):
        """Main execution method"""
        self.print_banner()
        
        if not self.check_permissions():
            sys.exit(1)
        
        self.load_config()
        options, _ = self.get_arguments()
        
        # Handle special options
        if options.list_interfaces:
            interfaces = self.list_interfaces()
            print(f"\n{Colors.HEADER}Available Network Interfaces:{Colors.ENDC}")
            for interface in interfaces:
                current_mac = self.get_current_mac(interface)
                print(f"  {Colors.OKBLUE}{interface}{Colors.ENDC}: {current_mac}")
            sys.exit(0)
        
        if options.status:
            self.show_interface_status()
            sys.exit(0)
        
        if options.restore:
            self.restore_original_mac()
            sys.exit(0)
        
        # Set verbose mode
        if options.verbose:
            self.verbose_mode = True
        
        # Get parameters
        interface = options.interface
        mac = options.mac
        time_interval = options.time
        
        # Interactive mode if no arguments provided
        if not interface:
            interface, mac, time_interval = self.interactive_mode()
            if not interface:
                sys.exit(1)
        
        # Validate interface
        if not self.interface_exists(interface):
            # Try auto-detection
            detected = self.auto_detect_interface()
            if detected:
                print(f"{Colors.WARNING}Interface {interface} not found. Using {detected}{Colors.ENDC}")
                interface = detected
            else:
                self.print_status(f"Interface {interface} not found", success=False)
                sys.exit(1)
        
        # Get MAC address if not provided
        if not mac:
            mac = input(f"{Colors.OKBLUE}Enter MAC address (or 'r' for random): {Colors.ENDC}").strip()
        
        # Parse time interval
        try:
            interval = self.parse_time(time_interval) if time_interval else 0
        except ValueError as e:
            self.print_status(str(e), success=False)
            sys.exit(1)
        
        # Execute MAC changing logic
        if interval == 0:
            # Single change
            self.single_mac_change(interface, mac)
        else:
            # Periodic changes
            self.periodic_mac_change(interface, interval)

    def single_mac_change(self, interface, mac_input):
        """Perform a single MAC address change"""
        # Generate MAC based on input
        if mac_input.lower() == 'r':
            new_mac = self.generate_random_mac()
        elif mac_input.lower() in self.get_vendor_prefixes():
            new_mac = self.generate_random_mac(vendor=mac_input.lower())
            self.print_status(f"Generated {mac_input.lower()} vendor MAC: {new_mac}")
        else:
            new_mac = mac_input.upper()
            if not self.validate_mac(new_mac):
                self.print_status("Invalid MAC address format (should be XX:XX:XX:XX:XX:XX)", success=False)
                sys.exit(1)
        
        current_mac = self.get_current_mac(interface)
        self.print_status(f"Current MAC: {current_mac}" if current_mac else "Could not determine current MAC")
        
        if self.change_mac(interface, new_mac):
            # Verify change
            actual_mac = self.get_current_mac(interface)
            if actual_mac and actual_mac.upper() == new_mac.upper():
                self.print_status(f"Successfully changed MAC address to: {actual_mac}")
                
                # Test connectivity
                self.test_connectivity(interface)
            else:
                self.print_status("Failed to verify MAC address change", success=False)
        else:
            self.print_status("Failed to change MAC address", success=False)

    def periodic_mac_change(self, interface, interval):
        """Perform periodic MAC address changes"""
        print(f"{Colors.WARNING}[!] Periodic mode: MAC will be randomly generated{Colors.ENDC}")
        
        # Format interval for display
        if interval >= 3600:
            interval_str = f"{interval // 3600}h {(interval % 3600) // 60}m"
        elif interval >= 60:
            interval_str = f"{interval // 60}m {interval % 60}s"
        else:
            interval_str = f"{interval}s"
        
        self.print_status(f"Changing MAC address every {interval_str}. Press Ctrl+C to stop.")
        
        change_count = 0
        try:
            while self.running:
                new_mac = self.generate_random_mac()
                
                if self.change_mac(interface, new_mac):
                    change_count += 1
                    actual_mac = self.get_current_mac(interface)
                    if actual_mac and actual_mac.upper() == new_mac.upper():
                        self.print_status(f"Change #{change_count}: {actual_mac}")
                    else:
                        self.print_status("Failed to verify MAC address change", success=False)
                else:
                    self.print_status("Failed to change MAC address", success=False)
                
                # Smart sleep with early exit check
                for _ in range(interval):
                    if not self.running:
                        break
                    time.sleep(1)
                    
        except KeyboardInterrupt:
            print(f"\n{Colors.OKBLUE}[!] Stopped by user after {change_count} changes{Colors.ENDC}")

    def test_connectivity(self, interface):
        """Test network connectivity after MAC change"""
        try:
            # Simple ping test
            result = subprocess.run(["ping", "-c", "1", "-W", "3", "8.8.8.8"], 
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if result.returncode == 0:
                self.print_status("Network connectivity verified")
            else:
                self.print_status("Warning: Network connectivity test failed", success=False)
        except Exception:
            self.print_status("Could not test network connectivity", success=False)

    def get_mac_vendor_info(self, mac):
        """Get vendor information from MAC address (first 3 octets)"""
        if not mac or len(mac) < 8:
            return "Unknown"
        
        prefix = mac[:8].upper()
        vendor_map = {
            '00:1B:63': 'Apple', '00:1F:F3': 'Apple', '3C:15:C2': 'Apple',
            '00:12:FB': 'Samsung', '88:32:9B': 'Samsung', 'E8:50:8B': 'Samsung',
            '00:14:22': 'Dell', '18:03:73': 'Dell', '74:86:7A': 'Dell',
            '00:1F:29': 'HP', '3C:52:82': 'HP', '98:90:96': 'HP',
            '00:01:42': 'Cisco', '00:02:16': 'Cisco',
            '00:50:F2': 'Microsoft', '7C:1E:52': 'Microsoft',
            '00:1A:11': 'Google', '54:26:96': 'Google', 'F4:F5:D8': 'Google'
        }
        
        return vendor_map.get(prefix, "Unknown Vendor")

    def show_detailed_status(self, interface):
        """Show detailed interface status"""
        current_mac = self.get_current_mac(interface)
        vendor = self.get_mac_vendor_info(current_mac)
        original_mac = self.original_mac.get(interface, "Not backed up")
        
        print(f"\n{Colors.HEADER}=== Detailed Status for {interface} ==={Colors.ENDC}")
        print(f"{Colors.OKBLUE}Current MAC:{Colors.ENDC} {current_mac}")
        print(f"{Colors.OKBLUE}Vendor:{Colors.ENDC} {vendor}")
        print(f"{Colors.OKBLUE}Original MAC:{Colors.ENDC} {original_mac}")
        
        # Show recent changes from log
        self.show_recent_changes(interface)

    def show_recent_changes(self, interface=None):
        """Show recent MAC address changes from log"""
        try:
            if not self.log_file.exists():
                return
            
            with open(self.log_file, 'r') as f:
                logs = json.load(f)
            
            # Filter by interface if specified
            if interface:
                logs = [log for log in logs if log.get('interface') == interface]
            
            # Show last 5 changes
            recent_logs = logs[-5:] if logs else []
            
            if recent_logs:
                print(f"\n{Colors.HEADER}=== Recent Changes ==={Colors.ENDC}")
                for log in recent_logs:
                    timestamp = datetime.fromisoformat(log['timestamp']).strftime("%Y-%m-%d %H:%M:%S")
                    action = log.get('action', 'change')
                    print(f"{Colors.CYAN}{timestamp}{Colors.ENDC} - {log['interface']}: "
                          f"{log.get('old_mac', 'N/A')} → {log.get('new_mac', 'N/A')} ({action})")
        except Exception as e:
            self.print_status(f"Could not read change log: {str(e)}", success=False)

    def validate_environment(self):
        """Validate system environment and dependencies"""
        required_commands = ['ifconfig', 'ip']
        missing_commands = []
        
        for cmd in required_commands:
            try:
                subprocess.run([cmd, '--version'], stdout=subprocess.PIPE, 
                             stderr=subprocess.PIPE, check=True)
            except (subprocess.CalledProcessError, FileNotFoundError):
                missing_commands.append(cmd)
        
        if missing_commands:
            self.print_status(f"Warning: Missing commands: {', '.join(missing_commands)}", success=False)
            self.print_status("Install with: sudo apt install net-tools iproute2", success=False)
            return False
        
        return True

    def cleanup_on_exit(self):
        """Cleanup operations before exit"""
        if self.original_mac:
            print(f"\n{Colors.OKBLUE}[!] Remember: Use -R to restore original MAC addresses{Colors.ENDC}")

def main():
    """Main function with enhanced error handling"""
    try:
        changer = MACChanger()
        
        # Validate environment
        if not changer.validate_environment():
            print(f"{Colors.WARNING}[!] Some features may not work properly{Colors.ENDC}")
        
        changer.run()
        changer.cleanup_on_exit()
        
    except KeyboardInterrupt:
        print(f"\n{Colors.OKBLUE}[!] Interrupted by user{Colors.ENDC}")
        sys.exit(0)
    except Exception as e:
        print(f"{Colors.FAIL}[!] Unexpected error: {str(e)}{Colors.ENDC}")
        sys.exit(1)

if __name__ == "__main__":
    main()
