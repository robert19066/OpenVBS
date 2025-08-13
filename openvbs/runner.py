import os
import subprocess
import time
import threading
import json
import hashlib
import shutil
from typing import Optional, Dict, List, Tuple, Any
from datetime import datetime
from pathlib import Path

version = "V4.0"

try:
    from colorama import Fore, Style, Back, init
    init(autoreset=True)
    COLORAMA_AVAILABLE = True
except ImportError:
    # Graceful fallback if colorama is not installed
    class DummyColor:
        RESET_ALL = ""
    Fore = Style = Back = DummyColor()
    for attr in ['RED', 'GREEN', 'YELLOW', 'CYAN', 'BLUE', 'MAGENTA', 'WHITE', 'BLACK']:
        setattr(Fore, attr, "")
        setattr(Back, attr, "")
    Style.BRIGHT = Style.DIM = Style.RESET_ALL = ""
    COLORAMA_AVAILABLE = False

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VBS_OUTPUT_PATH = os.path.join(BASE_DIR, 'files', 'windows', 'output.vbs')
CACHE_DIR = os.path.join(BASE_DIR, 'files', 'cache')
LOGS_DIR = os.path.join(BASE_DIR, 'files', 'logs')
TEMPLATES_DIR = os.path.join(BASE_DIR, 'files', 'templates')
PROFILE_PATH = os.path.join(BASE_DIR, 'files', 'profile.json')

# Ensure directories exist
for directory in [CACHE_DIR, LOGS_DIR, TEMPLATES_DIR]:
    os.makedirs(directory, exist_ok=True)

class TerminalStyle:
    """Advanced terminal styling utilities."""
    
    # Unicode symbols
    SYMBOLS = {
        'checkmark': '✓',
        'cross': '✗',
        'rocket': '🚀',
        'clock': '⏱️',
        'file': '📄',
        'folder': '📁',
        'warning': '⚠️',
        'error': '❌',
        'info': 'ℹ️',
        'star': '⭐',
        'lightning': '⚡',
        'gear': '⚙️',
        'shield': '🛡️',
        'magnify': '🔍',
        'chart': '📊',
        'trophy': '🏆',
        'fire': '🔥',
        'diamond': '💎',
        'target': '🎯'
    }
    
    # Box drawing characters
    BOX = {
        'top_left': '╭',
        'top_right': '╮',
        'bottom_left': '╰',
        'bottom_right': '╯',
        'horizontal': '─',
        'vertical': '│',
        'cross': '┼',
        'tee_down': '┬',
        'tee_up': '┴',
        'tee_right': '├',
        'tee_left': '┤'
    }
    
    @staticmethod
    def gradient_text(text: str, start_color: str, end_color: str) -> str:
        """Create gradient text effect (simplified for terminal)."""
        if len(text) <= 1:
            return f"{start_color}{text}{Style.RESET_ALL}"
        
        # Simple alternating colors for gradient effect
        result = ""
        for i, char in enumerate(text):
            color = start_color if i % 2 == 0 else end_color
            result += f"{color}{char}"
        return result + Style.RESET_ALL
    
    @staticmethod
    def animated_dots(duration: int = 3) -> None:
        """Animated loading dots."""
        dots = ['   ', '.  ', '.. ', '...']
        for _ in range(duration * 4):
            for dot in dots:
                print(f"\r{Fore.CYAN}Loading{dot}", end='', flush=True)
                time.sleep(0.25)
        print()
    
    @staticmethod
    def progress_bar(current: int, total: int, width: int = 50, 
                    prefix: str = '', suffix: str = '') -> str:
        """Create a styled progress bar."""
        percent = (current / total) * 100
        filled_length = int(width * current // total)
        bar = '█' * filled_length + '░' * (width - filled_length)
        
        return (f"{prefix} {Fore.CYAN}[{Fore.GREEN}{bar}{Fore.CYAN}] "
                f"{Fore.YELLOW}{percent:6.2f}% {suffix}")

class PerformanceProfiler:
    """Advanced performance profiling for VBS execution."""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.memory_usage = []
        self.cpu_samples = []
        self.profile_data = {}
    
    def start_profiling(self):
        """Start performance profiling."""
        self.start_time = time.time()
        self.profile_data = {
            'start_time': datetime.now().isoformat(),
            'system_info': self._get_system_info()
        }
    
    def end_profiling(self):
        """End performance profiling."""
        self.end_time = time.time()
        self.profile_data.update({
            'end_time': datetime.now().isoformat(),
            'duration': self.end_time - self.start_time,
            'memory_peak': max(self.memory_usage) if self.memory_usage else 0,
            'cpu_avg': sum(self.cpu_samples) / len(self.cpu_samples) if self.cpu_samples else 0
        })
    
    def _get_system_info(self) -> Dict[str, str]:
        """Get basic system information."""
        return {
            'os': os.name,
            'python_version': f"{os.sys.version_info.major}.{os.sys.version_info.minor}",
            'platform': os.sys.platform,
            'cpu_count': str(os.cpu_count()),
            'working_dir': os.getcwd()
        }
    
    def save_profile(self, filename: str = None):
        """Save profiling data to file."""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"profile_{timestamp}.json"
        
        profile_path = os.path.join(LOGS_DIR, filename)
        with open(profile_path, 'w') as f:
            json.dump(self.profile_data, f, indent=2)
        
        return profile_path

class VBSAnalyzer:
    """Advanced VBScript analysis and optimization."""
    
    @staticmethod
    def analyze_script(vbs_path: str) -> Dict[str, Any]:
        """Perform comprehensive script analysis."""
        if not os.path.exists(vbs_path):
            return {'error': 'File not found'}
        
        with open(vbs_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        lines = content.split('\n')
        
        analysis = {
            'file_size': len(content),
            'line_count': len(lines),
            'non_empty_lines': len([l for l in lines if l.strip()]),
            'comment_lines': len([l for l in lines if l.strip().startswith("'")]),
            'function_count': content.count('Function ') + content.count('Sub '),
            'variable_count': content.count('Dim ') + content.count('Set '),
            'complexity_score': VBSAnalyzer._calculate_complexity(content),
            'security_warnings': VBSAnalyzer._check_security(content),
            'optimization_suggestions': VBSAnalyzer._suggest_optimizations(content),
            'checksum': hashlib.md5(content.encode()).hexdigest()
        }
        
        return analysis
    
    @staticmethod
    def _calculate_complexity(content: str) -> int:
        """Calculate script complexity score."""
        complexity = 0
        keywords = ['If ', 'For ', 'While ', 'Do ', 'Select ', 'Function ', 'Sub ']
        for keyword in keywords:
            complexity += content.count(keyword)
        return complexity
    
    @staticmethod
    def _check_security(content: str) -> List[str]:
        """Check for potential security issues."""
        warnings = []
        risky_patterns = [
            ('WScript.Shell', 'Shell execution detected'),
            ('cmd.exe', 'Command line execution'),
            ('powershell', 'PowerShell execution'),
            ('CreateObject("Excel', 'Excel automation'),
            ('Registry', 'Registry manipulation'),
            ('XMLHTTP', 'Network requests'),
            ('FileSystemObject', 'File system access')
        ]
        
        for pattern, warning in risky_patterns:
            if pattern in content:
                warnings.append(warning)
        
        return warnings
    
    @staticmethod
    def _suggest_optimizations(content: str) -> List[str]:
        """Suggest performance optimizations."""
        suggestions = []
        
        if content.count('MsgBox') > 5:
            suggestions.append('Consider reducing MsgBox usage for better performance')
        
        if 'On Error Resume Next' in content and 'On Error Goto 0' not in content:
            suggestions.append('Add proper error handling with "On Error Goto 0"')
        
        if content.count('CreateObject') > 3:
            suggestions.append('Consider reusing COM objects instead of creating new ones')
        
        return suggestions

class CLIThemeManager:
    """Manage CLI themes and visual styles."""
    
    THEMES = {
        'neon': {
            'primary': Fore.MAGENTA + Style.BRIGHT,
            'secondary': Fore.CYAN + Style.BRIGHT,
            'success': Fore.GREEN + Style.BRIGHT,
            'warning': Fore.YELLOW + Style.BRIGHT,
            'error': Fore.RED + Style.BRIGHT,
            'accent': Fore.BLUE + Style.BRIGHT,
            'text': Fore.WHITE
        },
        'matrix': {
            'primary': Fore.GREEN + Style.BRIGHT,
            'secondary': Fore.GREEN,
            'success': Fore.WHITE + Style.BRIGHT,
            'warning': Fore.YELLOW,
            'error': Fore.RED,
            'accent': Fore.GREEN + Style.DIM,
            'text': Fore.GREEN
        },
        'ocean': {
            'primary': Fore.BLUE + Style.BRIGHT,
            'secondary': Fore.CYAN,
            'success': Fore.GREEN,
            'warning': Fore.YELLOW,
            'error': Fore.RED,
            'accent': Fore.BLUE,
            'text': Fore.WHITE
        },
        'fire': {
            'primary': Fore.RED + Style.BRIGHT,
            'secondary': Fore.YELLOW + Style.BRIGHT,
            'success': Fore.GREEN,
            'warning': Fore.YELLOW,
            'error': Fore.RED + Style.BRIGHT,
            'accent': Fore.MAGENTA,
            'text': Fore.WHITE
        }
    }
    
    def __init__(self, theme: str = 'neon'):
        self.current_theme = theme
        self.colors = self.THEMES.get(theme, self.THEMES['neon'])
    
    def switch_theme(self, theme: str):
        """Switch to a different theme."""
        if theme in self.THEMES:
            self.current_theme = theme
            self.colors = self.THEMES[theme]
            return True
        return False

class SmartCache:
    """Smart caching system for VBS execution results."""
    
    def __init__(self):
        self.cache_file = os.path.join(CACHE_DIR, 'execution_cache.json')
        self.load_cache()
    
    def load_cache(self):
        """Load cache from file."""
        try:
            with open(self.cache_file, 'r') as f:
                self.cache_data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.cache_data = {}
    
    def save_cache(self):
        """Save cache to file."""
        with open(self.cache_file, 'w') as f:
            json.dump(self.cache_data, f, indent=2)
    
    def get_file_hash(self, file_path: str) -> str:
        """Get MD5 hash of file content."""
        if not os.path.exists(file_path):
            return ""
        
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def is_cached(self, file_path: str) -> bool:
        """Check if file result is cached."""
        file_hash = self.get_file_hash(file_path)
        return file_hash in self.cache_data
    
    def get_cached_result(self, file_path: str) -> Optional[Dict]:
        """Get cached execution result."""
        file_hash = self.get_file_hash(file_path)
        return self.cache_data.get(file_hash)
    
    def cache_result(self, file_path: str, result: Dict):
        """Cache execution result."""
        file_hash = self.get_file_hash(file_path)
        self.cache_data[file_hash] = {
            **result,
            'cached_at': datetime.now().isoformat(),
            'file_path': file_path
        }
        self.save_cache()

class NextLevelCLI:
    """Ultra next-level CLI for OpenVBS framework."""
    
    def __init__(self, theme: str = 'neon'):
        self.theme_manager = CLIThemeManager(theme)
        self.profiler = PerformanceProfiler()
        self.analyzer = VBSAnalyzer()
        self.cache = SmartCache()
        self.style = TerminalStyle()
        self.execution_history = []
        self.load_user_profile()
        self.commands = {}  # CLI command registry
        
        
    def register_command(self, name: str, handler):
        """Register a CLI command from a plugin."""
        self.commands[name] = handler

    def load_user_profile(self):
        """Load user preferences and statistics."""
        try:
            with open(PROFILE_PATH, 'r') as f:
                self.profile = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            self.profile = {
                'executions_count': 0,
                'total_runtime': 0,
                'favorite_theme': 'neon',
                'last_used': datetime.now().isoformat(),
                'achievements': []
            }
    
    def save_user_profile(self):
        """Save user profile."""
        with open(PROFILE_PATH, 'w') as f:
            json.dump(self.profile, f, indent=2)
    
    def print_animated_banner(self):
        """Print animated startup banner."""
        colors = self.theme_manager.colors
        
        banner_lines = [
            "   ██████╗ ██████╗ ███████╗███╗   ██╗██╗   ██╗██████╗ ███████╗",
            "  ██╔═══██╗██╔══██╗██╔════╝████╗  ██║██║   ██║██╔══██╗██╔════╝",
            "  ██║   ██║██████╔╝█████╗  ██╔██╗ ██║██║   ██║██████╔╝███████╗",
            "  ██║   ██║██╔═══╝ ██╔══╝  ██║╚██╗██║╚██╗ ██╔╝██╔══██╗╚════██║",
            "  ╚██████╔╝██║     ███████╗██║ ╚████║ ╚████╔╝ ██████╔╝███████║",
            "   ╚═════╝ ╚═╝     ╚══════╝╚═╝  ╚═══╝  ╚═══╝  ╚═════╝ ╚══════╝"
        ]
        
        print(f"\n{colors['primary']}")
        for line in banner_lines:
            print(line)
            time.sleep(0.1)
        
        print(f"{colors['secondary']}")
        print(f"                    Next-Level VBScript Framework {version}")
        print(f"                    {self.style.SYMBOLS['lightning']} Powered by AI-Enhanced Execution {self.style.SYMBOLS['lightning']}")
        print(f"{Style.RESET_ALL}")
    
    def print_system_dashboard(self, file_info: Dict):
        """Print comprehensive system dashboard."""
        colors = self.theme_manager.colors
        
        # Main info box
        self._print_box_section("SYSTEM DASHBOARD", [
            f"{self.style.SYMBOLS['target']} Current Theme: {colors['accent']}{self.theme_manager.current_theme.upper()}{colors['text']}",
            f"{self.style.SYMBOLS['chart']} Executions: {colors['accent']}{self.profile['executions_count']}{colors['text']}",
            f"{self.style.SYMBOLS['clock']} Total Runtime: {colors['accent']}{self.profile['total_runtime']:.2f}s{colors['text']}",
            f"{self.style.SYMBOLS['trophy']} Achievements: {colors['accent']}{len(self.profile['achievements'])}{colors['text']}"
        ])
        
        # File analysis
        if file_info['exists']:
            analysis = self.analyzer.analyze_script(file_info['path'])
            self._print_analysis_section(analysis, file_info)
    
    def _print_box_section(self, title: str, items: List[str]):
        """Print a styled box section."""
        colors = self.theme_manager.colors
        box = self.style.BOX
        
        # Calculate box width
        max_width = max(len(title) + 4, max(len(item.replace('\033[', '').replace('m', '')) for item in items) + 4, 60)
        
        print(f"{colors['primary']}{box['top_left']}{box['horizontal'] * (max_width - 2)}{box['top_right']}")
        print(f"{box['vertical']} {colors['secondary']}{Style.BRIGHT}{title.center(max_width - 4)}{colors['primary']} {box['vertical']}")
        print(f"{box['tee_right']}{box['horizontal'] * (max_width - 2)}{box['tee_left']}")
        
        for item in items:
            padding = max_width - len(item.replace('\033[', '').replace('m', '')) - 4
            print(f"{box['vertical']} {colors['text']}{item}{' ' * padding} {colors['primary']}{box['vertical']}")
        
        print(f"{box['bottom_left']}{box['horizontal'] * (max_width - 2)}{box['bottom_right']}{Style.RESET_ALL}")
    
    def _print_analysis_section(self, analysis: Dict, file_info: Dict):
        """Print detailed file analysis."""
        colors = self.theme_manager.colors
        
        # Performance metrics
        metrics = [
            f"{self.style.SYMBOLS['file']} Size: {colors['accent']}{analysis['file_size']} bytes{colors['text']} ({analysis['line_count']} lines)",
            f"{self.style.SYMBOLS['gear']} Complexity: {colors['accent']}{analysis['complexity_score']}{colors['text']}",
            f"{self.style.SYMBOLS['lightning']} Functions: {colors['accent']}{analysis['function_count']}{colors['text']}",
            f"{self.style.SYMBOLS['diamond']} Variables: {colors['accent']}{analysis['variable_count']}{colors['text']}"
        ]
        
        self._print_box_section("SCRIPT ANALYSIS", metrics)
        
        # Security warnings
        if analysis['security_warnings']:
            warnings = [f"{self.style.SYMBOLS['warning']} {warning}" for warning in analysis['security_warnings']]
            print(f"\n{colors['warning']}")
            self._print_box_section("SECURITY ANALYSIS", warnings)
        
        # Optimizations
        if analysis['optimization_suggestions']:
            suggestions = [f"{self.style.SYMBOLS['target']} {suggestion}" for suggestion in analysis['optimization_suggestions']]
            print(f"\n{colors['secondary']}")
            self._print_box_section("OPTIMIZATION TIPS", suggestions)
    
    def print_execution_phase(self, phase: str):
        """Print current execution phase with animation."""
        colors = self.theme_manager.colors
        
        phases = {
            'initialize': f"{self.style.SYMBOLS['gear']} Initializing execution environment",
            'analyze': f"{self.style.SYMBOLS['magnify']} Analyzing script structure",
            'cache_check': f"{self.style.SYMBOLS['diamond']} Checking execution cache",
            'execute': f"{self.style.SYMBOLS['rocket']} Launching VBScript engine",
            'monitor': f"{self.style.SYMBOLS['chart']} Monitoring performance",
            'complete': f"{self.style.SYMBOLS['checkmark']} Execution complete"
        }
        
        print(f"\n{colors['secondary']}{Style.BRIGHT}{'─' * 50}")
        print(f"{colors['primary']}{phases.get(phase, phase)}")
        print(f"{colors['secondary']}{'─' * 50}{Style.RESET_ALL}")
    
    def show_live_progress(self, duration: float):
        """Show live progress during execution."""
        colors = self.theme_manager.colors
        
        start_time = time.time()
        
        print(f"{colors['secondary']}Live Progress Monitor:")
        
        while time.time() - start_time < duration:
            elapsed = time.time() - start_time
            progress = min(elapsed / duration * 100, 100)
            
            bar = self.style.progress_bar(
                int(progress), 100, 40,
                f"{self.style.SYMBOLS['rocket']}",
                f"({elapsed:.1f}s)"
            )
            print(f"\r{bar}", end='', flush=True)
            time.sleep(0.1)
        
        print(f"\n{colors['success']}{self.style.SYMBOLS['checkmark']} Execution completed!{Style.RESET_ALL}")
    
    def print_execution_summary(self, result_data: Dict):
        """Print comprehensive execution summary."""
        colors = self.theme_manager.colors
        
        # Status indicator
        status_symbol = self.style.SYMBOLS['checkmark'] if result_data['returncode'] == 0 else self.style.SYMBOLS['cross']
        status_color = colors['success'] if result_data['returncode'] == 0 else colors['error']
        
        print(f"\n{status_color}{Style.BRIGHT}")
        print("┌" + "─" * 58 + "┐")
        print(f"│{' ' * 18}EXECUTION SUMMARY{' ' * 18}│")
        print("├" + "─" * 58 + "┤")
        
        summary_items = [
            f"Status: {status_symbol} {'SUCCESS' if result_data['returncode'] == 0 else 'FAILED'}",
            f"Duration: {self.style.SYMBOLS['clock']} {result_data['duration']:.3f}s",
            f"Exit Code: {result_data['returncode']}",
            f"Output Lines: {len(result_data.get('stdout', '').splitlines())}",
            f"Memory Usage: {result_data.get('memory_peak', 0)} MB",
            f"Cache Hit: {'Yes' if result_data.get('from_cache', False) else 'No'}"
        ]
        
        for item in summary_items:
            print(f"│ {item:<56} │")
        
        print("└" + "─" * 58 + "┘")
        print(Style.RESET_ALL)
        
        # Show achievements
        self._check_and_show_achievements(result_data)
    
    def _check_and_show_achievements(self, result_data: Dict):
        """Check and display new achievements."""
        colors = self.theme_manager.colors
        new_achievements = []
        
        # Check for achievements
        if self.profile['executions_count'] >= 10 and 'veteran' not in self.profile['achievements']:
            new_achievements.append('veteran')
        
        if result_data['duration'] < 0.1 and 'speed_demon' not in self.profile['achievements']:
            new_achievements.append('speed_demon')
        
        if result_data['returncode'] == 0 and 'perfectionist' not in self.profile['achievements']:
            new_achievements.append('perfectionist')
        
        # Show new achievements
        if new_achievements:
            print(f"\n{colors['success']}{Style.BRIGHT}")
            print(f"{self.style.SYMBOLS['trophy']} NEW ACHIEVEMENTS UNLOCKED! {self.style.SYMBOLS['trophy']}")
            
            for achievement in new_achievements:
                achievement_names = {
                    'veteran': 'Script Veteran (10+ executions)',
                    'speed_demon': 'Speed Demon (< 0.1s execution)',
                    'perfectionist': 'Perfectionist (Error-free execution)'
                }
                print(f"{self.style.SYMBOLS['star']} {achievement_names.get(achievement, achievement)}")
                self.profile['achievements'].append(achievement)
            
            print(Style.RESET_ALL)
    
    def execute_with_features(self, vbs_path: Optional[str] = None, 
                             use_cache: bool = True, 
                             profile_performance: bool = True,
                             show_live_progress: bool = True) -> int:
        """Execute VBScript with all next-level features."""
        path_to_run = vbs_path or VBS_OUTPUT_PATH
        
        # Startup sequence
        self.print_animated_banner()
        time.sleep(1)
        
        # Get file info
        file_info = {
            'path': path_to_run,
            'exists': os.path.exists(path_to_run),
            'size': os.path.getsize(path_to_run) if os.path.exists(path_to_run) else 0
        }
        
        # Show dashboard
        self.print_system_dashboard(file_info)
        
        if not file_info['exists']:
            print(f"\n{self.theme_manager.colors['error']}{Style.BRIGHT}")
            print(f"{self.style.SYMBOLS['error']} Script file not found!")
            print(f"Path: {path_to_run}")
            return 1
        
        # Check cache
        if use_cache:
            self.print_execution_phase('cache_check')
            if self.cache.is_cached(path_to_run):
                cached_result = self.cache.get_cached_result(path_to_run)
                print(f"{self.theme_manager.colors['success']}{self.style.SYMBOLS['diamond']} Using cached result!")
                self.print_execution_summary({**cached_result, 'from_cache': True})
                return cached_result['returncode']
        
        # Start profiling
        if profile_performance:
            self.profiler.start_profiling()
        
        # Execute phases
        self.print_execution_phase('initialize')
        time.sleep(0.5)
        
        self.print_execution_phase('analyze')
        time.sleep(0.3)
        
        self.print_execution_phase('execute')
        
        start_time = time.time()
        
        # Execute the script
        try:
            result = subprocess.run(
                ['cscript', '//nologo', path_to_run],
                capture_output=True,
                text=True,
                check=False,
                timeout=300
            )
            
            duration = time.time() - start_time
            
            # End profiling
            if profile_performance:
                self.profiler.end_profiling()
                profile_path = self.profiler.save_profile()
            
            # Prepare result data
            result_data = {
                'returncode': result.returncode,
                'stdout': result.stdout,
                'stderr': result.stderr,
                'duration': duration,
                'timestamp': datetime.now().isoformat()
            }
            
            # Cache result
            if use_cache and result.returncode == 0:
                self.cache.cache_result(path_to_run, result_data)
            
            # Update profile
            self.profile['executions_count'] += 1
            self.profile['total_runtime'] += duration
            self.profile['last_used'] = datetime.now().isoformat()
            self.save_user_profile()
            
            # Show final summary
            self.print_execution_phase('complete')
            self.print_execution_summary(result_data)
            
            # Show output if present
            if result.stdout.strip():
                colors = self.theme_manager.colors
                print(f"\n{colors['secondary']}")
                self._print_box_section("SCRIPT OUTPUT", result.stdout.strip().split('\n'))
            
            if result.stderr.strip():
                colors = self.theme_manager.colors
                print(f"\n{colors['error']}")
                self._print_box_section("ERROR OUTPUT", result.stderr.strip().split('\n'))
            
            return result.returncode
            
        except subprocess.TimeoutExpired:
            print(f"\n{self.theme_manager.colors['error']}{Style.BRIGHT}")
            print(f"{self.style.SYMBOLS['error']} Execution timed out!")
            return 124
        
        except Exception as e:
            print(f"\n{self.theme_manager.colors['error']}{Style.BRIGHT}")
            print(f"{self.style.SYMBOLS['error']} Fatal error: {e}")
            return 2

# Main execution functions
def execute_vbs(vbs_path: Optional[str] = None, **kwargs) -> int:
    """Execute VBScript with next-level CLI features."""
    cli = NextLevelCLI()
    return cli.execute_with_features(vbs_path, **kwargs)

def execute_vbs_quiet(vbs_path: Optional[str] = None) -> int:
    """Execute VBScript with minimal output (legacy mode)."""
    path_to_run = vbs_path or VBS_OUTPUT_PATH
    
    if not os.path.exists(path_to_run):
        print(f"{Fore.RED}[ERROR] File not found: {path_to_run}")
        return 1
    
    try:
        result = subprocess.run(
            ['cscript', '//nologo', path_to_run],
            capture_output=True,
            text=True,
            check=False,
            timeout=300
        )
        
        status_color = Fore.GREEN if result.returncode == 0 else Fore.RED
        print(f"{status_color}[OpenVBS] Execution finished. Code: {result.returncode}")
        
        if result.stdout.strip():
            print(f"{Fore.CYAN}Output: {result.stdout.strip()}")
        
        if result.stderr.strip():
            print(f"{Fore.RED}Errors: {result.stderr.strip()}")
        
        return result.returncode
        
    except Exception as e:
        print(f"{Fore.RED}[ERROR] {e}")
        return 2

# Theme switching function
def switch_theme(theme: str):
    """Switch CLI theme."""
    cli = NextLevelCLI()
    if cli.theme_manager.switch_theme(theme):
        cli.profile['favorite_theme'] = theme
        cli.save_user_profile()
        print(f"{Fore.GREEN}✓ Theme switched to: {theme}")
        return True
    else:
        available = list(CLIThemeManager.THEMES.keys())
        print(f"{Fore.RED}✗ Invalid theme. Available: {', '.join(available)}")
        return False

# Cache management functions
def clear_cache():
    """Clear execution cache."""
    cache = SmartCache()
    cache.cache_data = {}
    cache.save_cache()
    print(f"{Fore.GREEN}✓ Execution cache cleared!")

def show_cache_stats():
    """Show cache statistics."""
    cache = SmartCache()
    cache_size = len(cache.cache_data)
    
    if cache_size == 0:
        print(f"{Fore.YELLOW}Cache is empty")
        return
    
    print(f"{Fore.CYAN}Cache Statistics:")
    print(f"  Cached executions: {cache_size}")
    
    # Show recent cache entries
    sorted_entries = sorted(
        cache.cache_data.items(),
        key=lambda x: x[1].get('cached_at', ''),
        reverse=True
    )[:5]
    
    print(f"  Recent entries:")
    for hash_key, entry in sorted_entries:
        filename = os.path.basename(entry.get('file_path', 'unknown'))
        cached_time = entry.get('cached_at', 'unknown')
        duration = entry.get('duration', 0)
        print(f"    • {filename} - {duration:.3f}s - {cached_time[:19]}")

# Profile management
def show_profile():
    """Show user profile and statistics."""
    cli = NextLevelCLI()
    colors = cli.theme_manager.colors
    
    print(f"\n{colors['primary']}{Style.BRIGHT}")
    print("╭─────────── USER PROFILE ───────────╮")
    print(f"│ Executions: {cli.profile['executions_count']:>23} │")
    print(f"│ Total Runtime: {cli.profile['total_runtime']:>18.2f}s │")
    print(f"│ Theme: {cli.profile['favorite_theme']:>28} │")
    print(f"│ Achievements: {len(cli.profile['achievements']):>21} │")
    print("╰────────────────────────────────────╯")
    
    if cli.profile['achievements']:
        print(f"\n{colors['secondary']}🏆 Achievements:")
        achievement_names = {
            'veteran': 'Script Veteran',
            'speed_demon': 'Speed Demon',
            'perfectionist': 'Perfectionist'
        }
        for achievement in cli.profile['achievements']:
            name = achievement_names.get(achievement, achievement)
            print(f"  ⭐ {name}")
    
    print(Style.RESET_ALL)

def reset_profile():
    """Reset user profile."""
    if os.path.exists(PROFILE_PATH):
        os.remove(PROFILE_PATH)
    print(f"{Fore.GREEN}✓ User profile reset!")

# Advanced diagnostic functions
def run_diagnostics():
    """Run comprehensive system diagnostics."""
    cli = NextLevelCLI()
    colors = cli.theme_manager.colors
    
    print(f"{colors['primary']}{Style.BRIGHT}")
    print("🔍 Running OpenVBS Diagnostics...")
    print("─" * 40)
    
    checks = [
        ("VBScript Engine", lambda: shutil.which('cscript') is not None),
        ("Output Directory", lambda: os.path.exists(os.path.dirname(VBS_OUTPUT_PATH))),
        ("Cache Directory", lambda: os.path.exists(CACHE_DIR)),
        ("Logs Directory", lambda: os.path.exists(LOGS_DIR)),
        ("Colorama Support", lambda: COLORAMA_AVAILABLE),
        ("Write Permissions", lambda: os.access(os.path.dirname(VBS_OUTPUT_PATH), os.W_OK))
    ]
    
    all_passed = True
    for check_name, check_func in checks:
        try:
            result = check_func()
            status = "✓ PASS" if result else "✗ FAIL"
            color = colors['success'] if result else colors['error']
            print(f"{color}{status} {colors['text']}{check_name}")
            if not result:
                all_passed = False
        except Exception as e:
            print(f"{colors['error']}✗ ERROR {colors['text']}{check_name}: {e}")
            all_passed = False
    
    print("─" * 40)
    if all_passed:
        print(f"{colors['success']}🎉 All diagnostics passed!")
    else:
        print(f"{colors['error']}⚠️  Some issues detected. Check system configuration.")
    
    print(Style.RESET_ALL)

# Template system
def create_template(name: str, vbs_path: str = None):
    """Create a template from current or specified VBS file."""
    source_path = vbs_path or VBS_OUTPUT_PATH
    
    if not os.path.exists(source_path):
        print(f"{Fore.RED}✗ Source file not found: {source_path}")
        return False
    
    template_path = os.path.join(TEMPLATES_DIR, f"{name}.vbs")
    shutil.copy2(source_path, template_path)
    
    # Add template metadata
    metadata = {
        'name': name,
        'created_at': datetime.now().isoformat(),
        'source_file': source_path,
        'description': f"Template created from {os.path.basename(source_path)}"
    }
    
    metadata_path = os.path.join(TEMPLATES_DIR, f"{name}.json")
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"{Fore.GREEN}✓ Template '{name}' created successfully!")
    return True

def list_templates():
    """List available templates."""
    if not os.path.exists(TEMPLATES_DIR):
        print(f"{Fore.YELLOW}No templates directory found.")
        return
    
    templates = [f for f in os.listdir(TEMPLATES_DIR) if f.endswith('.vbs')]
    
    if not templates:
        print(f"{Fore.YELLOW}No templates found.")
        return
    
    print(f"{Fore.CYAN}📋 Available Templates:")
    for template in templates:
        name = os.path.splitext(template)[0]
        metadata_path = os.path.join(TEMPLATES_DIR, f"{name}.json")
        
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)
            desc = metadata.get('description', 'No description')
            created = metadata.get('created_at', 'Unknown')[:19]
        else:
            desc = "Legacy template"
            created = "Unknown"
        
        print(f"  📄 {name}")
        print(f"      {desc}")
        print(f"      Created: {created}")

def use_template(name: str, target_path: str = None):
    """Use a template to create a new VBS file."""
    template_path = os.path.join(TEMPLATES_DIR, f"{name}.vbs")
    
    if not os.path.exists(template_path):
        print(f"{Fore.RED}✗ Template '{name}' not found.")
        list_templates()
        return False
    
    target = target_path or VBS_OUTPUT_PATH
    
    # Ensure target directory exists
    os.makedirs(os.path.dirname(target), exist_ok=True)
    
    shutil.copy2(template_path, target)
    print(f"{Fore.GREEN}✓ Template '{name}' applied to {target}")
    return True

# Interactive mode
def interactive_mode():
    """Launch interactive OpenVBS mode."""
    cli = NextLevelCLI()
    colors = cli.theme_manager.colors
    
    cli.print_animated_banner()
    
    print(f"\n{colors['secondary']}Welcome to OpenVBS Interactive Mode!")
    print(f"Type 'help' for commands, 'exit' to quit.\n")
    
    commands = {
        'help': lambda: print_interactive_help(),
        'execute': lambda: cli.execute_with_features(),
        'analyze': lambda: analyze_current_script(),
        'theme': lambda theme: switch_theme(theme.split()[1] if len(theme.split()) > 1 else 'neon'),
        'cache': lambda: show_cache_stats(),
        'profile': lambda: show_profile(),
        'templates': lambda: list_templates(),
        'diagnostics': lambda: run_diagnostics(),
        'clear': lambda: os.system('cls' if os.name == 'nt' else 'clear'),
        'exit': lambda: print(f"{colors['success']}Goodbye! 👋") or exit(0)
    }
    
    while True:
        try:
            cmd = input(f"{colors['primary']}OpenVBS> {colors['text']}").strip().lower()
            
            if not cmd:
                continue
            
            cmd_name = cmd.split()[0]
            
            if cmd_name in commands:
                if cmd_name in ['theme']:
                    commands[cmd_name](cmd)
                else:
                    commands[cmd_name]()
            else:
                print(f"{colors['error']}Unknown command: {cmd}")
                print(f"Type 'help' for available commands.")
                
        except KeyboardInterrupt:
            print(f"\n{colors['warning']}Use 'exit' to quit.")
        except EOFError:
            break

def print_interactive_help():
    """Print interactive mode help."""
    help_text = """
🔧 Available Commands:
─────────────────────
  execute      - Run current VBScript with full features
  analyze      - Analyze current script
  theme <name> - Switch CLI theme (neon, matrix, ocean, fire)
  cache        - Show cache statistics  
  profile      - Show user profile
  templates    - List available templates
  diagnostics  - Run system diagnostics
  clear        - Clear screen
  help         - Show this help
  exit         - Exit interactive mode

🎨 Available Themes: neon, matrix, ocean, fire
📊 Use 'profile' to see your execution statistics!
    """
    print(help_text)

def analyze_current_script():
    """Analyze the current VBS script."""
    if not os.path.exists(VBS_OUTPUT_PATH):
        print(f"{Fore.RED}No script found to analyze.")
        return
    
    analyzer = VBSAnalyzer()
    analysis = analyzer.analyze_script(VBS_OUTPUT_PATH)
    
    cli = NextLevelCLI()
    cli._print_analysis_section(analysis, {'path': VBS_OUTPUT_PATH})