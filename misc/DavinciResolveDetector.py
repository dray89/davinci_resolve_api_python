import subprocess
import platform
import os
from typing import List, Dict, Optional

class DaVinciResolveDetector:
    """
    Cross-platform DaVinci Resolve process detector for Upwork service
    Supports Windows, macOS, and Linux
    """
    
    def __init__(self):
        self.system = platform.system()
        
        # Common process names by platform
        self.process_names = {
            'Windows': ['resolve.exe', 'DaVinciResolve.exe', 'Resolve.exe'],
            'Darwin': ['resolve', 'DaVinciResolve', 'Resolve'],  # macOS
            'Linux': ['resolve', 'DaVinciResolve', 'davinci-resolve', 'davinci_resolve']
        }
        
        # Common installation paths for validation
        self.install_paths = {
            'Windows': [
                r'C:\Program Files\Blackmagic Design\DaVinci Resolve',
                r'C:\Program Files (x86)\Blackmagic Design\DaVinci Resolve'
            ],
            'Darwin': [
                '/Applications/DaVinci Resolve',
                '/opt/resolve'
            ],
            'Linux': [
                '/opt/resolve',
                '/usr/local/resolve',
                os.path.expanduser('~/resolve')
            ]
        }
    
    def is_davinci_running(self) -> Dict[str, any]:
        """
        Check if DaVinci Resolve is running
        Returns dict with status, processes found, and additional info
        """
        result = {
            'is_running': False,
            'processes': [],
            'system': self.system,
            'method_used': '',
            'error': None
        }
        
        try:
            if self.system == 'Windows':
                result.update(self._check_windows())
            elif self.system == 'Darwin':  # macOS
                result.update(self._check_macos())
            elif self.system == 'Linux':
                result.update(self._check_linux())
            else:
                result['error'] = f"Unsupported system: {self.system}"
                
        except Exception as e:
            result['error'] = str(e)
            
        result['is_running'] = len(result['processes']) > 0
        return result
    
    def _check_windows(self) -> Dict[str, any]:
        """Windows-specific process detection"""
        processes = []
        method_used = 'tasklist'
        
        try:
            # Method 1: Use tasklist with findstr
            cmd = 'tasklist | findstr /i "resolve"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
            
            if result.stdout:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if any(proc_name.lower() in line.lower() for proc_name in self.process_names['Windows']):
                        processes.append(line.strip())
            
        except subprocess.TimeoutExpired:
            method_used += ' (timeout)'
        except Exception as e:
            return {'processes': [], 'method_used': f'tasklist failed: {e}', 'error': str(e)}
        
        return {'processes': processes, 'method_used': method_used, 'error': None}
    
    def _check_macos(self) -> Dict[str, any]:
        """macOS-specific process detection"""
        processes = []
        method_used = 'ps + pgrep'
        
        try:
            # Try pgrep first (more efficient)
            for proc_name in self.process_names['Darwin']:
                try:
                    result = subprocess.run(['pgrep', '-i', proc_name], 
                                          capture_output=True, text=True, timeout=5)
                    if result.stdout.strip():
                        processes.extend(result.stdout.strip().split('\n'))
                except:
                    continue
            
            # If pgrep didn't work, try ps aux
            if not processes:
                method_used = 'ps aux'
                cmd = 'ps aux | grep -i resolve | grep -v grep | grep -v systemd'
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
                
                if result.stdout:
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        if any(proc_name.lower() in line.lower() for proc_name in self.process_names['Darwin']):
                            processes.append(line.strip())
            
        except Exception as e:
            return {'processes': [], 'method_used': f'macOS detection failed: {e}', 'error': str(e)}
        
        return {'processes': processes, 'method_used': method_used, 'error': None}
    
    def _check_linux(self) -> Dict[str, any]:
        """Linux-specific process detection"""
        processes = []
        method_used = 'pgrep + ps'
        
        try:
            # Try pgrep first
            for proc_name in self.process_names['Linux']:
                try:
                    # Try exact match first
                    result = subprocess.run(['pgrep', '-x', proc_name], 
                                          capture_output=True, text=True, timeout=5)
                    if result.stdout.strip():
                        processes.extend(result.stdout.strip().split('\n'))
                        continue
                    
                    # Try partial match if exact fails
                    result = subprocess.run(['pgrep', '-i', proc_name], 
                                          capture_output=True, text=True, timeout=5)
                    if result.stdout.strip():
                        processes.extend(result.stdout.strip().split('\n'))
                        
                except:
                    continue
            
            # If pgrep didn't work, try ps aux (excluding systemd-resolved)
            if not processes:
                method_used = 'ps aux'
                cmd = 'ps aux | grep -i -E "(resolve|davinci)" | grep -v grep | grep -v systemd-resolved'
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=10)
                
                if result.stdout:
                    lines = result.stdout.strip().split('\n')
                    for line in lines:
                        if any(proc_name.lower() in line.lower() for proc_name in self.process_names['Linux']):
                            processes.append(line.strip())
            
        except Exception as e:
            return {'processes': [], 'method_used': f'Linux detection failed: {e}', 'error': str(e)}
        
        return {'processes': processes, 'method_used': method_used, 'error': None}
    
    def is_davinci_installed(self) -> Dict[str, any]:
        """Check if DaVinci Resolve is installed on the system"""
        result = {
            'is_installed': False,
            'install_path': None,
            'paths_checked': []
        }
        
        if self.system in self.install_paths:
            for path in self.install_paths[self.system]:
                result['paths_checked'].append(path)
                if os.path.exists(path):
                    result['is_installed'] = True
                    result['install_path'] = path
                    break
        
        return result
    
    def get_detailed_status(self) -> Dict[str, any]:
        """Get comprehensive status including installation and running status"""
        running_status = self.is_davinci_running()
        install_status = self.is_davinci_installed()
        
        return {
            'system_info': {
                'os': self.system,
                'platform': platform.platform(),
                'architecture': platform.architecture()[0]
            },
            'installation': install_status,
            'running': running_status,
            'summary': {
                'installed': install_status['is_installed'],
                'running': running_status['is_running'],
                'process_count': len(running_status['processes'])
            }
        }


# Example usage for your Upwork service
def main():
    detector = DaVinciResolveDetector()
    
    print("=== DaVinci Resolve Detection Service ===")
    print(f"Operating System: {detector.system}")
    
    # Check if running
    status = detector.is_davinci_running()
    print(f"\nIs DaVinci Resolve running? {status['is_running']}")
    
    if status['processes']:
        print(f"Found {len(status['processes'])} DaVinci processes:")
        for i, proc in enumerate(status['processes'], 1):
            print(f"  {i}. {proc}")
    
    print(f"Detection method: {status['method_used']}")
    
    if status['error']:
        print(f"Error: {status['error']}")
    
    # Check installation
    install_info = detector.is_davinci_installed()
    print(f"\nIs DaVinci Resolve installed? {install_info['is_installed']}")
    if install_info['install_path']:
        print(f"Installation path: {install_info['install_path']}")
    
    # Get full detailed status
    print("\n=== Detailed Status ===")
    detailed = detector.get_detailed_status()
    import json
    print(json.dumps(detailed, indent=2))


if __name__ == "__main__":
    main()
