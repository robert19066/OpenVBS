import os
import subprocess
import time
from typing import Optional

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
    COLORAMA_AVAILABLE = True
except ImportError:
    # Graceful fallback if colorama is not installed
    class DummyColor:
        RESET_ALL = ""
    Fore = Style = DummyColor()
    Fore.RED = Fore.GREEN = Fore.YELLOW = Fore.CYAN = Fore.BLUE = Fore.MAGENTA = ""
    Style.BRIGHT = Style.DIM = ""
    COLORAMA_AVAILABLE = False

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VBS_OUTPUT_PATH = os.path.join(BASE_DIR, 'files', 'windows', 'output.vbs')

def _get_file_info(file_path: str) -> dict:
    """Get file information for display."""
    if not os.path.exists(file_path):
        return {"exists": False}
    
    stat = os.stat(file_path)
    return {
        "exists": True,
        "size": stat.st_size,
        "lines": len(open(file_path, 'r', encoding='utf-8', errors='ignore').readlines()),
        "modified": time.ctime(stat.st_mtime)
    }

def _print_header():
    """Print a styled header."""
    print(f"{Fore.MAGENTA}{Style.BRIGHT}╭─ OpenVBS Framework v2.0 ─╮")
    print(f"{Fore.MAGENTA}│  VBScript Generation Tool  │")
    print(f"{Fore.MAGENTA}╰───────────────────────────╯{Style.RESET_ALL}")

def _print_file_stats(file_info: dict, file_path: str):
    """Print file statistics in a formatted way."""
    if not file_info["exists"]:
        print(f"{Fore.YELLOW}📄 Script: {os.path.basename(file_path)} {Fore.RED}(not found)")
        return
    
    size_str = f"{file_info['size']} bytes" if file_info['size'] < 1024 else f"{file_info['size']/1024:.1f} KB"
    print(f"{Fore.CYAN}📄 Script: {Fore.WHITE}{os.path.basename(file_path)}")
    print(f"{Fore.CYAN}   Size: {Fore.WHITE}{size_str} {Style.DIM}({file_info['lines']} lines)")
    print(f"{Fore.CYAN}   Path: {Fore.WHITE}{Style.DIM}{file_path}")

def _print_execution_start():
    """Print execution start indicator."""
    print(f"\n{Fore.GREEN}{Style.BRIGHT}🚀 Executing VBScript...")
    print(f"{Fore.GREEN}{'─' * 40}")

def _print_execution_result(returncode: int, duration: float):
    """Print execution result with timing."""
    if returncode == 0:
        print(f"{Fore.GREEN}{'─' * 40}")
        print(f"{Fore.GREEN}{Style.BRIGHT}✅ Execution completed successfully!")
        print(f"{Fore.GREEN}⏱️  Duration: {duration:.2f}s")
    else:
        print(f"{Fore.RED}{'─' * 40}")
        print(f"{Fore.RED}{Style.BRIGHT}❌ Execution failed (exit code: {returncode})")
        print(f"{Fore.RED}⏱️  Duration: {duration:.2f}s")

def _print_output_section(title: str, content: str, color: str):
    """Print a formatted output section."""
    if not content.strip():
        return
    
    print(f"\n{color}{Style.BRIGHT}📋 {title}:")
    print(f"{color}{'─' * (len(title) + 3)}")
    
    # Add line numbers for better readability
    lines = content.strip().split('\n')
    for i, line in enumerate(lines, 1):
        line_num = f"{i:2d}│ "
        print(f"{Style.DIM}{line_num}{Style.RESET_ALL}{color}{line}")

def execute_vbs(vbs_path: Optional[str] = None, verbose: bool = True) -> int:
    """
    Execute a VBScript file using cscript.exe with an enhanced CLI experience.
    
    Args:
        vbs_path: Path to the VBS file to execute (defaults to VBS_OUTPUT_PATH)
        verbose: Whether to show detailed output (default: True)
    
    Returns:
        Exit code from the VBScript execution
    """
    path_to_run = vbs_path or VBS_OUTPUT_PATH
    
    if verbose:
        _print_header()
    
    # Get file information
    file_info = _get_file_info(path_to_run)
    
    if verbose:
        _print_file_stats(file_info, path_to_run)
    
    # Check if file exists
    if not file_info["exists"]:
        if verbose:
            print(f"\n{Fore.RED}{Style.BRIGHT}❌ Error: VBScript file not found!")
            print(f"{Fore.RED}💡 Tip: Make sure you've generated the script first using OpenVBS functions.")
        else:
            print(f"{Fore.RED}[ERROR] File not found: {path_to_run}")
        return 1
    
    # Check if file is empty
    if file_info["size"] == 0:
        if verbose:
            print(f"\n{Fore.YELLOW}{Style.BRIGHT}⚠️  Warning: VBScript file is empty!")
            print(f"{Fore.YELLOW}💡 Tip: Add some OpenVBS commands before executing.")
        else:
            print(f"{Fore.YELLOW}[WARNING] Empty file: {path_to_run}")
        return 1
    
    if verbose:
        _print_execution_start()
    
    start_time = time.time()
    
    try:
        # Execute the VBScript
        result = subprocess.run(
            ['cscript', '//nologo', path_to_run],
            capture_output=True,
            text=True,
            check=False,
            timeout=300  # 5 minute timeout
        )
        
        duration = time.time() - start_time
        
        if verbose:
            _print_execution_result(result.returncode, duration)
            
            # Show output sections
            _print_output_section("Standard Output", result.stdout, Fore.CYAN)
            _print_output_section("Error Output", result.stderr, Fore.RED)
            
            # Final status
            print(f"\n{Fore.WHITE}{Style.BRIGHT}Exit Code: {result.returncode}")
        else:
            # Minimal output mode
            status_color = Fore.GREEN if result.returncode == 0 else Fore.RED
            print(f"{status_color}[OpenVBS] Execution finished. Code: {result.returncode} ({duration:.2f}s)")
            
            if result.stdout.strip():
                print(f"{Fore.CYAN}Output: {result.stdout.strip()}")
            
            if result.stderr.strip():
                print(f"{Fore.RED}Errors: {result.stderr.strip()}")
        
        return result.returncode
        
    except subprocess.TimeoutExpired:
        duration = time.time() - start_time
        print(f"\n{Fore.RED}{Style.BRIGHT}⏰ Execution timed out after {duration:.1f}s")
        print(f"{Fore.RED}💡 Tip: Your script may have an infinite loop or be waiting for input.")
        return 124  # timeout exit code
        
    except KeyboardInterrupt:
        duration = time.time() - start_time
        print(f"\n{Fore.YELLOW}{Style.BRIGHT}🛑 Execution interrupted by user ({duration:.2f}s)")
        return 130  # typical exit code for Ctrl+C
        
    except FileNotFoundError:
        print(f"\n{Fore.RED}{Style.BRIGHT}❌ Error: 'cscript.exe' not found!")
        print(f"{Fore.RED}💡 Tip: Make sure you're running this on Windows with Windows Script Host installed.")
        return 127  # command not found
        
    except Exception as e:
        duration = time.time() - start_time
        print(f"\n{Fore.RED}{Style.BRIGHT}💥 Fatal error: {e}")
        print(f"{Fore.RED}⏱️  Duration: {duration:.2f}s")
        return 2

def execute_vbs_quiet(vbs_path: Optional[str] = None) -> int:
    """Execute VBScript with minimal output."""
    return execute_vbs(vbs_path, verbose=False)