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

class MACChanger:
    def __init__(self):
        self.original_macs = {}
        self.log_file = Path.home() / ".mac_changer_log.json"
        self.running = False
        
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
~ Powered by Məmmədli Nurlan (Təhsil məqsədi üçün)
Email: nurlanmammadli2@gmail.com
LinkedIn: https://www.linkedin.com/in/nurlan-məmmədli-b6a55b308/
{Colors.ENDC}""")

    def get_arguments(self):
        parser = optparse.OptionParser(description="MAC Address Changer Tool (Təhsil məqsədi üçün)")
        parser.add_option("-I", "--interface", dest="interface", 
                         help="Network interface to change MAC address (e.g., eth0, wlan0)")
        parser.add_option("-T", "--time", dest="time", 
                         help="Change interval (e.g., 1h, 30m, 10s)")
        parser.add_option("-M", "--mac", dest="mac", 
                         help="Specific MAC address or 'r' for random")
        parser.add_option("-R", "--restore", dest="restore", action="store_true",
                         help="Restore original MAC address")
        parser.add_option("-L", "--list", dest="list_interfaces", action="store_true",
                         help="List available network interfaces")
        parser.add_option("-V", "--verbose", dest="verbose", action="store_true",
                         help="Enable verbose output")
        parser.add_option("--backup", dest="backup", action="store_true",
                         help="Backup current MAC address before changing")
        return parser.parse_args()

    def check_root_privileges(self):
        """Check if running with root privileges"""
        if os.geteuid() != 0:
            self.print_status("Bu skript root icazələri tələb edir. 'sudo python3 script.py' istifadə edin.", success=False)
            return False
        return True

    def get_available_interfaces(self):
        """Get list of available network interfaces"""
        try:
            # Linux sistem üçün
            if os.path.exists('/sys/class/net'):
                interfaces = [f for f in os.listdir('/sys/class/net') if f != 'lo']
                return interfaces
            
            # Alternativ üsul
            result = subprocess.run(['ip', 'link', 'show'], 
                                  capture_output=True, text=True, check=True)
            interfaces = []
            for line in result.stdout.split('\n'):
                if ': ' in line and not line.strip().startswith('lo:'):
                    interface = line.split(': ')[1].split('@')[0]
                    interfaces.append(interface)
            return interfaces
        except:
            # Köhnə sistem üçün fallback
            try:
                result = subprocess.run(['ifconfig', '-a'], 
                                      capture_output=True, text=True, check=True)
                interfaces = re.findall(r'^(\w+):', result.stdout, re.MULTILINE)
                return [i for i in interfaces if i != 'lo']
            except:
                return []

    def list_interfaces(self):
        """List all available network interfaces with their current MAC addresses"""
        interfaces = self.get_available_interfaces()
        if not interfaces:
            self.print_status("Heç bir interface tapılmadı", success=False)
            return
            
        print(f"\n{Colors.OKBLUE}Mövcud Network Interface-lər:{Colors.ENDC}")
        print("-" * 50)
        for interface in interfaces:
            current_mac = self.get_current_mac(interface)
            status = "UP" if self.is_interface_up(interface) else "DOWN"
            print(f"{Colors.OKGREEN}{interface:<15}{Colors.ENDC} MAC: {current_mac or 'N/A':<17} Status: {status}")

    def is_interface_up(self, interface):
        """Check if interface is up"""
        try:
            result = subprocess.run(['ip', 'link', 'show', interface], 
                                  capture_output=True, text=True, check=True)
            return 'state UP' in result.stdout
        except:
            try:
                result = subprocess.run(['ifconfig', interface], 
                                      capture_output=True, text=True, check=True)
                return 'UP' in result.stdout
            except:
                return False

    def generate_random_mac(self, vendor_prefix=None):
        """Generate a random valid MAC address with optional vendor prefix"""
        if vendor_prefix:
            # Vendor prefix istifadə et (ilk 3 oktet)
            if not re.match(r'^([0-9A-Fa-f]{2}[:]){2}([0-9A-Fa-f]{2})$', vendor_prefix):
                raise ValueError("Invalid vendor prefix format")
            prefix = vendor_prefix.replace(':', '')
            suffix = ''.join([random.choice("0123456789ABCDEF") for _ in range(6)])
            mac = prefix + suffix
        else:
            # Tamamilə random MAC
            mac = [random.choice("0123456789ABCDEF") for _ in range(12)]
            mac = ''.join(mac)
            
            # İlk okteti düzgün et (locally administered bit set)
            first_octet = int(mac[0:2], 16)
            first_octet = (first_octet & 0xFC) | 0x02  # Set locally administered bit
            mac = f"{first_octet:02X}" + mac[2:]
        
        return ':'.join([mac[i:i+2] for i in range(0, 12, 2)]).upper()

    def validate_mac(self, mac):
        """Validate MAC address format and check for validity"""
        if not re.match(r'^([0-9A-Fa-f]{2}[:]){5}([0-9A-Fa-f]{2})$', mac):
            return False, "Invalid MAC format"
        
        # Broadcast address yoxla
        if mac.upper() == "FF:FF:FF:FF:FF:FF":
            return False, "Broadcast MAC address is not allowed"
        
        # Multicast address yoxla
        first_octet = int(mac.split(':')[0], 16)
        if first_octet & 0x01:
            return False, "Multicast MAC address is not recommended"
            
        return True, "Valid"

    def backup_original_mac(self, interface):
        """Backup original MAC address"""
        if interface not in self.original_macs:
            mac = self.get_current_mac(interface)
            if mac:
                self.original_macs[interface] = mac
                self.save_backup()
                self.print_status(f"Original MAC backed up: {mac}")

    def save_backup(self):
        """Save backup to file"""
        try:
            backup_data = {
                'timestamp': datetime.now().isoformat(),
                'original_macs': self.original_macs
            }
            with open(self.log_file, 'w') as f:
                json.dump(backup_data, f, indent=2)
        except Exception as e:
            self.print_status(f"Backup saxlanıla bilmədi: {e}", success=False)

    def load_backup(self):
        """Load backup from file"""
        try:
            if self.log_file.exists():
                with open(self.log_file, 'r') as f:
                    data = json.load(f)
                    self.original_macs = data.get('original_macs', {})
                    return True
        except Exception as e:
            self.print_status(f"Backup yüklənə bilmədi: {e}", success=False)
        return False

    def restore_original_mac(self, interface):
        """Restore original MAC address"""
        self.load_backup()
        if interface in self.original_macs:
            original_mac = self.original_macs[interface]
            if self.change_mac(interface, original_mac):
                self.print_status(f"Original MAC restored: {original_mac}")
                return True
            else:
                self.print_status("Original MAC bərpa edilə bilmədi", success=False)
                return False
        else:
            self.print_status(f"Interface {interface} üçün backup tapılmadı", success=False)
            return False

    def change_mac(self, interface, new_mac):
        """Change MAC address of specified interface with better error handling"""
        try:
            # Interface mövcudluğunu yoxla
            if not self.interface_exists(interface):
                self.print_status(f"Interface {interface} mövcud deyil", success=False)
                return False
            
            # NetworkManager varsa dayandır
            self.handle_network_manager(interface, stop=True)
            
            # Interface-i söndür
            result = subprocess.run(["ip", "link", "set", "dev", interface, "down"], 
                                  capture_output=True, text=True, check=True)
            
            # MAC address dəyiş
            result = subprocess.run(["ip", "link", "set", "dev", interface, "address", new_mac], 
                                  capture_output=True, text=True, check=True)
            
            # Interface-i yandır
            result = subprocess.run(["ip", "link", "set", "dev", interface, "up"], 
                                  capture_output=True, text=True, check=True)
            
            # NetworkManager-i yenidən başlat
            self.handle_network_manager(interface, stop=False)
            
            # 1 saniyə gözlə verification üçün
            time.sleep(1)
            
            return True
            
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode().strip() if e.stderr else str(e)
            self.print_status(f"MAC dəyişdirmə uğursuz: {error_msg}", success=False)
            
            # Fallback: ifconfig istifadə et
            try:
                subprocess.run(["ifconfig", interface, "down"], check=True, stderr=subprocess.PIPE)
                subprocess.run(["ifconfig", interface, "hw", "ether", new_mac], check=True, stderr=subprocess.PIPE)
                subprocess.run(["ifconfig", interface, "up"], check=True, stderr=subprocess.PIPE)
                return True
            except subprocess.CalledProcessError:
                self.print_status("Fallback ifconfig də uğursuz oldu", success=False)
                return False
        except Exception as e:
            self.print_status(f"Gözlənilməz xəta: {str(e)}", success=False)
            return False

    def handle_network_manager(self, interface, stop=True):
        """Handle NetworkManager interference"""
        try:
            if stop:
                # NetworkManager-i dayandır
                subprocess.run(["nmcli", "device", "set", interface, "managed", "no"], 
                             capture_output=True, check=False)
            else:
                # NetworkManager-i yenidən aktiv et
                subprocess.run(["nmcli", "device", "set", interface, "managed", "yes"], 
                             capture_output=True, check=False)
        except:
            pass  # NetworkManager yoxdursa problem deyil

    def interface_exists(self, interface):
        """Check if network interface exists with multiple methods"""
        # Sürətli yoxlama
        if os.path.exists(f'/sys/class/net/{interface}'):
            return True
            
        # ip command ilə yoxlama
        try:
            subprocess.run(["ip", "link", "show", interface], 
                          check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return True
        except subprocess.CalledProcessError:
            pass
        
        # ifconfig ilə yoxlama (fallback)
        try:
            subprocess.run(["ifconfig", interface], 
                          check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return True
        except subprocess.CalledProcessError:
            return False

    def get_current_mac(self, interface):
        """Get current MAC address with multiple fallback methods"""
        # Sürətli üsul: sysfs
        try:
            with open(f'/sys/class/net/{interface}/address', 'r') as f:
                return f.read().strip().upper()
        except:
            pass
        
        # ip command
        try:
            result = subprocess.check_output(["ip", "link", "show", interface], 
                                           universal_newlines=True, stderr=subprocess.PIPE)
            match = re.search(r'link/ether\s+([0-9a-fA-F:]{17})', result)
            if match:
                return match.group(1).upper()
        except:
            pass
        
        # ifconfig fallback
        try:
            result = subprocess.check_output(["ifconfig", interface], 
                                           universal_newlines=True, stderr=subprocess.PIPE)
            mac_patterns = [
                r'ether\s+([0-9a-fA-F:]{17})',
                r'HWaddr\s+([0-9a-fA-F:]{17})',
                r'([0-9a-fA-F:]{17})'
            ]
            for pattern in mac_patterns:
                match = re.search(pattern, result)
                if match:
                    return match.group(1).upper()
        except:
            pass
        
        return None

    def parse_time(self, time_str):
        """Parse time string into seconds with better validation"""
        if not time_str:
            return 0
        
        time_str = time_str.strip().lower()
        
        # Daha çox format dəstəyi
        patterns = [
            (r'^(\d+)h$', 3600),      # hours
            (r'^(\d+)m$', 60),        # minutes  
            (r'^(\d+)s$', 1),         # seconds
            (r'^(\d+)$', 1),          # default seconds
        ]
        
        for pattern, multiplier in patterns:
            match = re.match(pattern, time_str)
            if match:
                value = int(match.group(1))
                if value <= 0:
                    raise ValueError("Vaxt müsbət olmalıdır")
                if multiplier == 3600 and value > 24:
                    raise ValueError("Maksimum 24 saat ola bilər")
                if multiplier == 60 and value > 1440:
                    raise ValueError("Maksimum 1440 dəqiqə ola bilər")
                if multiplier == 1 and value > 86400:
                    raise ValueError("Maksimum 86400 saniyə ola bilər")
                return value * multiplier
        
        raise ValueError("Invalid time format. Nümunə: 1h, 30m, 10s")

    def print_status(self, message, success=True, verbose=False):
        """Print status message with timestamp and appropriate color"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = f"[{timestamp}] "
        
        if success:
            print(f"{prefix}{Colors.OKGREEN}[+] {message}{Colors.ENDC}")
        else:
            print(f"{prefix}{Colors.FAIL}[-] {message}{Colors.ENDC}")
        
        # Log-a yaz
        self.log_activity(message, success)

    def log_activity(self, message, success):
        """Log activity to file"""
        try:
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'message': message,
                'success': success
            }
            
            # Mövcud log-u oxu
            logs = []
            if self.log_file.exists():
                try:
                    with open(self.log_file, 'r') as f:
                        data = json.load(f)
                        logs = data.get('logs', [])
                except:
                    logs = []
            
            logs.append(log_entry)
            
            # Son 100 log-u saxla
            if len(logs) > 100:
                logs = logs[-100:]
            
            # Faylı yaz
            backup_data = {
                'original_macs': self.original_macs,
                'logs': logs
            }
            with open(self.log_file, 'w') as f:
                json.dump(backup_data, f, indent=2)
                
        except Exception as e:
            print(f"{Colors.WARNING}Log yazıla bilmədi: {e}{Colors.ENDC}")

    def signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        print(f"\n{Colors.WARNING}Proqram dayandırılır...{Colors.ENDC}")
        self.running = False
        
        # Orijinal MAC-ları bərpa etmək istəyirsən?
        try:
            choice = input(f"{Colors.OKBLUE}Orijinal MAC address-ləri bərpa etmək istəyirsiniz? (y/N): {Colors.ENDC}").strip().lower()
            if choice == 'y':
                for interface in self.original_macs:
                    self.restore_original_mac(interface)
        except:
            pass
        
        sys.exit(0)

    def interactive_mode(self):
        """Interactive mode for user-friendly operation"""
        print(f"\n{Colors.OKBLUE}İnteraktiv Rejim{Colors.ENDC}")
        print("=" * 30)
        
        # Interface seç
        interfaces = self.get_available_interfaces()
        if not interfaces:
            self.print_status("Heç bir interface tapılmadı", success=False)
            return
        
        print(f"\n{Colors.OKBLUE}Mövcud Interface-lər:{Colors.ENDC}")
        for i, interface in enumerate(interfaces, 1):
            current_mac = self.get_current_mac(interface)
            print(f"{i}. {interface} (MAC: {current_mac or 'N/A'})")
        
        try:
            choice = int(input(f"\n{Colors.OKBLUE}Interface seçin (1-{len(interfaces)}): {Colors.ENDC}")) - 1
            if not 0 <= choice < len(interfaces):
                raise ValueError
            interface = interfaces[choice]
        except (ValueError, IndexError):
            self.print_status("Yanlış seçim", success=False)
            return
        
        # MAC seç
        print(f"\n{Colors.OKBLUE}MAC Address seçenekləri:{Colors.ENDC}")
        print("1. Random MAC")
        print("2. Xüsusi MAC daxil et")
        print("3. Vendor-specific random MAC")
        
        try:
            mac_choice = int(input(f"{Colors.OKBLUE}Seçin (1-3): {Colors.ENDC}"))
        except ValueError:
            mac_choice = 1
        
        if mac_choice == 1:
            mac = self.generate_random_mac()
        elif mac_choice == 2:
            mac = input(f"{Colors.OKBLUE}MAC address daxil edin (XX:XX:XX:XX:XX:XX): {Colors.ENDC}").strip()
            is_valid, error = self.validate_mac(mac)
            if not is_valid:
                self.print_status(f"Invalid MAC: {error}", success=False)
                return
        elif mac_choice == 3:
            vendor = input(f"{Colors.OKBLUE}Vendor prefix daxil edin (XX:XX:XX): {Colors.ENDC}").strip()
            try:
                mac = self.generate_random_mac(vendor)
            except ValueError as e:
                self.print_status(str(e), success=False)
                return
        else:
            mac = self.generate_random_mac()
        
        # Interval seç
        interval_str = input(f"{Colors.OKBLUE}Dəyişmə intervalı (boş olarsa 1 dəfə): {Colors.ENDC}").strip()
        
        # Backup et
        self.backup_original_mac(interface)
        
        # Əməliyyatı icra et
        self.execute_mac_change(interface, mac, interval_str)

    def execute_mac_change(self, interface, mac, interval_str):
        """Execute MAC change operation"""
        try:
            interval = self.parse_time(interval_str) if interval_str else 0
        except ValueError as e:
            self.print_status(str(e), success=False)
            return
        
        if interval == 0:
            # Bir dəfəlik dəyişiklik
            self.single_mac_change(interface, mac)
        else:
            # Dövri dəyişikliklər
            self.periodic_mac_change(interface, interval)

    def single_mac_change(self, interface, mac):
        """Perform single MAC address change"""
        current_mac = self.get_current_mac(interface)
        self.print_status(f"Cari MAC: {current_mac}" if current_mac else "Cari MAC müəyyən edilə bilmədi")
        
        if self.change_mac(interface, mac):
            time.sleep(1)  # Verification üçün gözlə
            new_mac = self.get_current_mac(interface)
            if new_mac and new_mac.lower() == mac.lower():
                self.print_status(f"MAC uğurla dəyişdirildi: {new_mac}")
            else:
                self.print_status("MAC dəyişikliyi təsdiqlənə bilmədi", success=False)
        else:
            self.print_status("MAC dəyişdirmə uğursuz", success=False)

    def periodic_mac_change(self, interface, interval):
        """Perform periodic MAC address changes"""
        self.print_status(f"MAC address hər {interval} saniyədə dəyişəcək. Dayandırmaq üçün Ctrl+C")
        
        # Signal handler qur
        signal.signal(signal.SIGINT, self.signal_handler)
        self.running = True
        
        change_count = 0
        
        try:
            while self.running:
                mac = self.generate_random_mac()
                if self.change_mac(interface, mac):
                    time.sleep(1)  # Verification üçün
                    current_mac = self.get_current_mac(interface)
                    if current_mac and current_mac.lower() == mac.lower():
                        change_count += 1
                        self.print_status(f"MAC dəyişdirildi #{change_count}: {current_mac}")
                    else:
                        self.print_status("MAC dəyişikliyi təsdiqlənə bilmədi", success=False)
                else:
                    self.print_status("MAC dəyişdirmə uğursuz", success=False)
                
                # Intervalda gözlə
                for i in range(interval):
                    if not self.running:
                        break
                    time.sleep(1)
                    
        except KeyboardInterrupt:
            self.signal_handler(signal.SIGINT, None)

    def main(self):
        self.print_banner()
        
        # Root yoxlama
        if not self.check_root_privileges():
            sys.exit(1)
        
        options, _ = self.get_arguments()
        
        # Backup yüklə
        self.load_backup()
        
        # List interfaces
        if options.list_interfaces:
            self.list_interfaces()
            return
        
        # Restore option
        if options.restore:
            if not options.interface:
                options.interface = input(f"{Colors.OKBLUE}Bərpa etmək üçün interface daxil edin: {Colors.ENDC}").strip()
            self.restore_original_mac(options.interface)
            return
        
        # Interactive mode əgər heç bir parametr verilməyibsə
        if not any([options.interface, options.mac, options.time]):
            self.interactive_mode()
            return
        
        # Command line mode
        if not options.interface:
            self.print_status("Interface parametri tələb olunur (-I)", success=False)
            return
        
        # Backup et
        if options.backup or not options.mac:
            self.backup_original_mac(options.interface)
        
        # MAC təyin et
        if not options.mac:
            options.mac = 'r'  # Default random
        
        # Əməliyyatı icra et
        if options.mac.lower() == 'r':
            mac = self.generate_random_mac()
        else:
            mac = options.mac
            is_valid, error = self.validate_mac(mac)
            if not is_valid:
                self.print_status(f"Invalid MAC: {error}", success=False)
                return
        
        self.execute_mac_change(options.interface, mac, options.time)

def main():
    """Main entry point with comprehensive error handling"""
    try:
        changer = MACChanger()
        changer.main()
    except KeyboardInterrupt:
        print(f"\n{Colors.OKBLUE}İstifadəçi tərəfindən dayandırıldı{Colors.ENDC}")
        sys.exit(0)
    except Exception as e:
        print(f"{Colors.FAIL}Gözlənilməz xəta: {str(e)}{Colors.ENDC}")
        sys.exit(1)

if __name__ == "__main__":
    main()
