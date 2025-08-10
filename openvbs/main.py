import os
from openvbs import runner
import uuid
import json

# ===== PATHS =====
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VBS_OUTPUT_PATH = os.path.join(BASE_DIR, 'files', 'windows', 'output.vbs')
MODULES_DIR = os.path.join(BASE_DIR, 'files', 'modules')
CONFIG_PATH = os.path.join(BASE_DIR, 'files', 'config.json')

os.makedirs(MODULES_DIR, exist_ok=True)
os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)

# ===== INTERNAL HELPERS =====
def _write(content, mode='a'):
    os.makedirs(os.path.dirname(VBS_OUTPUT_PATH), exist_ok=True)
    with open(VBS_OUTPUT_PATH, mode, encoding='utf-8') as file:
        file.write(content + "\n")

def _read_vbs():
    if not os.path.exists(VBS_OUTPUT_PATH):
        return ""
    with open(VBS_OUTPUT_PATH, 'r', encoding='utf-8') as file:
        return file.read()

def _escape_string(text):
    """Escape quotes in VBS strings"""
    return str(text).replace('"', '""')

def _format_value(value):
    """Format Python values for VBS"""
    if isinstance(value, str):
        return f'"{_escape_string(value)}"'
    elif isinstance(value, bool):
        return "True" if value else "False"
    elif value is None:
        return "Null"
    else:
        return str(value)

# ===== MODULE FUNCTIONS =====
def export(name=None):
    """Save current VBS code as a module file."""
    content = _read_vbs().strip()
    if not content:
        print("[OpenVBS] No VBS code to export.")
        return

    if name is None:
        name = f"module_{len(os.listdir(MODULES_DIR))}.vbs"

    module_path = os.path.join(MODULES_DIR, name)
    with open(module_path, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"[OpenVBS] Exported module '{name}' ({len(content.splitlines())} lines)")

def get(name):
    """Append a module's code into the current VBS output."""
    module_path = os.path.join(MODULES_DIR, name)
    if not os.path.exists(module_path):
        print(f"[OpenVBS] Module '{name}' not found.")
        return

    with open(module_path, 'r', encoding='utf-8') as f:
        _write(f.read().strip())

    print(f"[OpenVBS] Imported module '{name}'")

def clear_modules():
    """Delete all stored modules."""
    for file in os.listdir(MODULES_DIR):
        os.remove(os.path.join(MODULES_DIR, file))
    print("[OpenVBS] Cleared all modules.")

# ===== CONFIGURATION SYSTEM =====
def load_config(config_file=None):
    """Load configuration from JSON file."""
    file_path = config_file or CONFIG_PATH
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            return json.load(f)
    return {}

def save_config(config_dict, config_file=None):
    """Save configuration to JSON file."""
    file_path = config_file or CONFIG_PATH
    with open(file_path, 'w') as f:
        json.dump(config_dict, f, indent=2)

def get_setting(key, default=None):
    """Get a configuration setting."""
    config = load_config()
    return config.get(key, default)

def set_setting(key, value):
    """Set a configuration setting."""
    config = load_config()
    config[key] = value
    save_config(config)

# ===== CORE FUNCTIONS =====
def clear_vbs():
    _write("", mode='w')

def clean_compile():
    print("[OpenVBS] Clearing previous VBS output.")
    clear_vbs()
    runner.execute_vbs()

def comment(text):
    """Add a comment to the VBS code."""
    _write(f"' {text}")

def code_block(label, code):
    """Add a labeled code block for organization."""
    _write(f"' === {label} ===")
    _write(code)
    _write(f"' === End {label} ===")

# ===== VARIABLES =====
def define_variable(name, value):
    _write(f'{name} = {_format_value(value)}')

def const_variable(name, value):
    _write(f'Const {name} = {_format_value(value)}')

# ===== ARRAYS AND COLLECTIONS =====
def define_array(name, size_or_items):
    """Define an array with size or initial items."""
    if isinstance(size_or_items, (list, tuple)):
        # Array with initial items
        items = ', '.join(_format_value(item) for item in size_or_items)
        _write(f'Dim {name}')
        _write(f'{name} = Array({items})')
    else:
        # Array with specific size
        _write(f'Dim {name}({size_or_items})')

def array_push(array_name, item):
    """Add item to the end of an array."""
    _write(f'ReDim Preserve {array_name}(UBound({array_name}) + 1)')
    _write(f'{array_name}(UBound({array_name})) = {_format_value(item)}')

def array_length(array_name):
    """Get array length."""
    _write(f'UBound({array_name}) + 1')

# ===== LOOPS =====
def do_while(condition, body, until=False):
    loop_type = "Until" if until else "While"
    _write(f'Do {loop_type} {condition}')
    _write(body)
    _write("Loop")

def for_loop(variable, start, end, step, body):
    """Create a for loop."""
    step_clause = f" Step {step}" if step != 1 else ""
    _write(f'For {variable} = {start} To {end}{step_clause}')
    _write(body)
    _write("Next")

def for_each(variable, collection, body):
    """Create a for each loop."""
    _write(f'For Each {variable} In {collection}')
    _write(body)
    _write("Next")

# ===== DECISIONS =====
def if_else(condition, true_content, false_content=""):
    _write(f'If {condition} Then')
    _write(true_content)
    if false_content:
        _write("Else")
        _write(false_content)
    _write("End If")

def select_case(variable, cases):
    """Create a Select Case statement."""
    _write(f'Select Case {variable}')
    for value, code in cases.items():
        if value == "default":
            _write("Case Else")
        else:
            _write(f'Case {_format_value(value)}')
        _write(f'    {code}')
    _write("End Select")

# ===== ERROR HANDLING =====
def on_error_resume_next():
    """Enable error handling - continue on error."""
    _write("On Error Resume Next")

def on_error_goto_zero():
    """Disable error handling."""
    _write("On Error Goto 0")

def error_handling(try_block, catch_block):
    """Try/catch style error handling."""
    _write("On Error Resume Next")
    _write(try_block)
    _write("If Err.Number <> 0 Then")
    _write(f"    {catch_block}")
    _write("    Err.Clear")
    _write("End If")
    _write("On Error Goto 0")

# ===== EVENTS =====
def on_event(event_name, content):
    _write(f'On {event_name}')
    _write(content)
    _write("End On")

# ===== FUNCTIONS =====
def define_function(name, parameters, body, return_value=None):
    params = ', '.join(parameters) if parameters else ""
    _write(f'Function {name}({params})')
    _write(body)
    if return_value:
        _write(f'    {name} = {_format_value(return_value)}')
    _write("End Function")

def define_subroutine(name, parameters, body):
    """Define a subroutine (procedure)."""
    params = ', '.join(parameters) if parameters else ""
    _write(f'Sub {name}({params})')
    _write(body)
    _write("End Sub")

def call_function(name, *args):
    """Call a function with arguments."""
    if args:
        args_str = ', '.join(_format_value(arg) for arg in args)
        _write(f'{name}({args_str})')
    else:
        _write(f'{name}()')

# ===== MESSAGE BOXES AND INPUT =====
def message_prompt(prompt="Undefined", buttonstyle=0, title="Undefined"):
    _write(f'MsgBox {_format_value(prompt)}, {buttonstyle}, {_format_value(title)}')

def input_prompt(prompt="Undefined", title="Undefined", default=""):
    default_clause = f', {_format_value(default)}' if default else ""
    _write(f'InputBox {_format_value(prompt)}, {_format_value(title)}{default_clause}')

def custom_dialog(title, message, buttons=None):
    """Create a custom dialog box."""
    if buttons is None:
        buttons = ["OK", "Cancel"]
    
    if len(buttons) == 1:
        button_style = 0  # OK only
    elif len(buttons) == 2:
        button_style = 1  # OK/Cancel
    else:
        button_style = 3  # Yes/No/Cancel
    
    _write(f'MsgBox {_format_value(message)}, {button_style}, {_format_value(title)}')

# ===== FILE SYSTEM OPERATIONS =====
def file_system_object():
    """Create a FileSystemObject."""
    _write('Set fso = CreateObject("Scripting.FileSystemObject")')

def create_file(path, content=""):
    """Create a new file with content."""
    file_system_object()
    _write(f'Set file = fso.CreateTextFile({_format_value(path)}, True)')
    if content:
        _write(f'file.Write {_format_value(content)}')
    _write('file.Close')

def read_file(path):
    """Read file content."""
    file_system_object()
    _write(f'Set file = fso.OpenTextFile({_format_value(path)}, 1)')
    _write('content = file.ReadAll')
    _write('file.Close')

def write_file(path, content, append=False):
    """Write content to file."""
    file_system_object()
    mode = 8 if append else 2  # 8 = append, 2 = write
    _write(f'Set file = fso.OpenTextFile({_format_value(path)}, {mode}, True)')
    _write(f'file.Write {_format_value(content)}')
    _write('file.Close')

def delete_file(path):
    """Delete a file."""
    file_system_object()
    _write(f'fso.DeleteFile {_format_value(path)}')

def file_exists(path):
    """Check if file exists."""
    file_system_object()
    _write(f'fso.FileExists({_format_value(path)})')

def folder_exists(path):
    """Check if folder exists."""
    file_system_object()
    _write(f'fso.FolderExists({_format_value(path)})')

def create_folder(path):
    """Create a folder."""
    file_system_object()
    _write(f'fso.CreateFolder {_format_value(path)}')

def get_files_in_folder(path):
    """Get all files in a folder."""
    file_system_object()
    _write(f'Set folder = fso.GetFolder({_format_value(path)})')
    _write('Set files = folder.Files')

# ===== WINDOWS INTEGRATION =====
def create_wsh_shell():
    """Create Windows Script Host Shell object."""
    _write('Set WshShell = CreateObject("WScript.Shell")')

def registry_read(key, value_name):
    """Read from Windows registry."""
    create_wsh_shell()
    full_key = f"{key}\\{value_name}" if value_name else key
    _write(f'WshShell.RegRead({_format_value(full_key)})')

def registry_write(key, value_name, value, reg_type="REG_SZ"):
    """Write to Windows registry."""
    create_wsh_shell()
    full_key = f"{key}\\{value_name}" if value_name else key
    _write(f'WshShell.RegWrite {_format_value(full_key)}, {_format_value(value)}, {_format_value(reg_type)}')

def get_env_var(name):
    """Get environment variable."""
    create_wsh_shell()
    _write(f'WshShell.ExpandEnvironmentStrings("%{name}%")')

def set_env_var(name, value):
    """Set environment variable."""
    create_wsh_shell()
    _write(f'WshShell.Environment("PROCESS")({_format_value(name)}) = {_format_value(value)}')

def shell_execute(command, window_style=1, wait_on_return=True):
    """Execute a shell command."""
    create_wsh_shell()
    wait = "True" if wait_on_return else "False"
    _write(f'WshShell.Run {_format_value(command)}, {window_style}, {wait}')

def run_program(path, args="", wait=True):
    """Run a program with arguments."""
    command = f'"{path}" {args}'.strip()
    shell_execute(command, wait_on_return=wait)

# ===== DATA PROCESSING =====
def string_replace(text, find, replace):
    """Replace text in string."""
    _write(f'Replace({text}, {_format_value(find)}, {_format_value(replace)})')

def string_split(text, delimiter):
    """Split string by delimiter."""
    _write(f'Split({text}, {_format_value(delimiter)})')

def string_length(text):
    """Get string length."""
    _write(f'Len({text})')

def string_upper(text):
    """Convert to uppercase."""
    _write(f'UCase({text})')

def string_lower(text):
    """Convert to lowercase."""
    _write(f'LCase({text})')

def string_trim(text):
    """Trim whitespace."""
    _write(f'Trim({text})')

def string_format(template, *args):
    """Format string with arguments."""
    # This is a simplified version - VBS doesn't have printf-style formatting
    result = template
    for i, arg in enumerate(args):
        result = result.replace(f'{{{i}}}', str(arg))
    _write(_format_value(result))

# ===== MATH OPERATIONS =====
def math_random(min_val=0, max_val=1):
    """Generate random number."""
    _write('Randomize')
    if min_val == 0 and max_val == 1:
        _write('Rnd()')
    else:
        _write(f'Int(({max_val} - {min_val} + 1) * Rnd + {min_val})')

def math_round(number, decimals=0):
    """Round number to specified decimals."""
    if decimals == 0:
        _write(f'Round({number})')
    else:
        _write(f'Round({number}, {decimals})')

def math_abs(number):
    """Get absolute value."""
    _write(f'Abs({number})')

def math_sqrt(number):
    """Get square root."""
    _write(f'Sqr({number})')

def math_power(base, exponent):
    """Raise to power."""
    _write(f'{base} ^ {exponent}')

# ===== DATE/TIME =====
def current_date():
    """Get current date."""
    _write('Date')

def current_time():
    """Get current time."""
    _write('Time')

def current_datetime():
    """Get current date and time."""
    _write('Now')

def date_add(date, interval, number):
    """Add interval to date."""
    _write(f'DateAdd({_format_value(interval)}, {number}, {date})')

def date_diff(interval, date1, date2):
    """Get difference between dates."""
    _write(f'DateDiff({_format_value(interval)}, {date1}, {date2})')

def format_date(date, format_string=""):
    """Format date."""
    if format_string:
        _write(f'FormatDateTime({date})')
    else:
        _write(f'FormatDateTime({date})')

# ===== NETWORK OPERATIONS =====
def create_http_object():
    """Create HTTP request object."""
    _write('Set http = CreateObject("MSXML2.XMLHTTP")')

def http_get(url, headers=None):
    """Perform HTTP GET request."""
    create_http_object()
    _write(f'http.Open "GET", {_format_value(url)}, False')
    if headers:
        for key, value in headers.items():
            _write(f'http.setRequestHeader {_format_value(key)}, {_format_value(value)}')
    _write('http.Send')
    _write('responseText = http.responseText')

def http_post(url, data, headers=None):
    """Perform HTTP POST request."""
    create_http_object()
    _write(f'http.Open "POST", {_format_value(url)}, False')
    if headers:
        for key, value in headers.items():
            _write(f'http.setRequestHeader {_format_value(key)}, {_format_value(value)}')
    _write(f'http.Send {_format_value(data)}')
    _write('responseText = http.responseText')

def download_file(url, local_path):
    """Download file from URL."""
    create_http_object()
    _write(f'http.Open "GET", {_format_value(url)}, False')
    _write('http.Send')
    
    file_system_object()
    _write(f'Set file = fso.CreateTextFile({_format_value(local_path)}, True)')
    _write('file.Write http.responseText')
    _write('file.Close')

# ===== DEBUGGING AND UTILITIES =====
def debug_print(message):
    """Print debug message."""
    _write(f'WScript.Echo "[DEBUG] " & {_format_value(message)}')

def log_to_file(message, log_file="debug.log"):
    """Log message to file."""
    write_file(log_file, f"[{current_datetime()}] {message}\n", append=True)

def assert_condition(condition, message="Assertion failed"):
    """Assert a condition."""
    _write(f'If Not ({condition}) Then')
    _write(f'    WScript.Echo "[ASSERT] {_escape_string(message)}"')
    _write(f'    WScript.Quit 1')
    _write('End If')

def generate_guid():
    """Generate a GUID string."""
    guid = str(uuid.uuid4())
    _write(f'guid = "{guid}"')
    return guid

def start_timer(name):
    """Start a performance timer."""
    _write(f'{name}_StartTime = Timer')

def end_timer(name):
    """End a performance timer and show elapsed time."""
    _write(f'{name}_EndTime = Timer')
    _write(f'WScript.Echo "[TIMER] {name}: " & ({name}_EndTime - {name}_StartTime) & " seconds"')

# ===== VALIDATION AND TYPE CHECKING =====
def is_empty(variable):
    _write(f'IsEmpty({variable})')

def is_null(variable):
    _write(f'IsNull({variable})')

def is_object(variable):
    _write(f'IsObject({variable})')

def is_numeric(variable):
    _write(f'IsNumeric({variable})')

def is_date(variable):
    _write(f'IsDate({variable})')

def type_name(variable):
    _write(f'TypeName({variable})')

def var_type(variable):
    _write(f'VarType({variable})')

# ===== OBJECT CREATION =====
def create_object(object_name):
    _write(f'Set obj = CreateObject({_format_value(object_name)})')

def get_object(object_path):
    """Get reference to existing object."""
    _write(f'Set obj = GetObject({_format_value(object_path)})')

# ===== SYSTEM INFORMATION =====
def wmi_query(query):
    """Execute WMI query."""
    _write('Set objWMIService = GetObject("winmgmts:")')
    _write(f'Set colItems = objWMIService.ExecQuery({_format_value(query)})')

def get_system_info():
    """Get basic system information."""
    wmi_query("SELECT * FROM Win32_ComputerSystem")
    _write('For Each objItem in colItems')
    _write('    WScript.Echo "Computer: " & objItem.Name')
    _write('    WScript.Echo "Memory: " & objItem.TotalPhysicalMemory')
    _write('Next')

def get_os_info():
    """Get operating system information."""
    wmi_query("SELECT * FROM Win32_OperatingSystem")
    _write('For Each objItem in colItems')
    _write('    WScript.Echo "OS: " & objItem.Caption')
    _write('    WScript.Echo "Version: " & objItem.Version')
    _write('Next')

# ===== ADVANCED UI =====
def show_notification(title, message, icon="info"):
    """Show system tray notification (Windows 10+)."""
    _write('Set objShell = CreateObject("WScript.Shell")')
    # This is a simplified notification - actual implementation would need PowerShell or COM
    _write(f'objShell.Popup {_format_value(message)}, 5, {_format_value(title)}, 64')

def file_picker_dialog(title="Select File", filter="*.*"):
    """Show file picker dialog."""
    _write('Set objDialog = CreateObject("SAFRCFileDlg.FileSave")')
    _write(f'objDialog.FileName = {_format_value(filter)}')
    _write('objDialog.ShowSave')

def folder_picker_dialog(title="Select Folder"):
    """Show folder picker dialog."""
    _write('Set objShell = CreateObject("Shell.Application")')
    _write(f'Set objFolder = objShell.BrowseForFolder(0, {_format_value(title)}, 0)')

# ===== EMAIL =====
def send_email(to, subject, body, smtp_server="", from_addr=""):
    """Send email (requires CDO configuration)."""
    _write('Set objMessage = CreateObject("CDO.Message")')
    _write('Set objConfig = CreateObject("CDO.Configuration")')
    
    if smtp_server:
        _write(f'objConfig.Fields("http://schemas.microsoft.com/cdo/configuration/smtpserver") = {_format_value(smtp_server)}')
        _write('objConfig.Fields("http://schemas.microsoft.com/cdo/configuration/smtpserverport") = 25')
        _write('objConfig.Fields.Update')
        _write('objMessage.Configuration = objConfig')
    
    if from_addr:
        _write(f'objMessage.From = {_format_value(from_addr)}')
    _write(f'objMessage.To = {_format_value(to)}')
    _write(f'objMessage.Subject = {_format_value(subject)}')
    _write(f'objMessage.TextBody = {_format_value(body)}')
    _write('objMessage.Send')

# ===== PASSWORD AND SECURITY =====
def snippet_password_input():
    """Snippet for secure password input."""
    code = '''Set objShell = CreateObject("WScript.Shell")
Set objIE = CreateObject("InternetExplorer.Application")
objIE.Navigate "about:blank"
objIE.Visible = False
objIE.Document.Body.innerHTML = "<input type='password' id='pwd'>"
password = objIE.Document.getElementById("pwd").value
objIE.Quit'''
    _write(code)

def snippet_admin_check():
    """Check if running as administrator."""
    code = '''Set objShell = CreateObject("WScript.Shell")
Set objWMI = GetObject("winmgmts:")
Set colItems = objWMI.ExecQuery("SELECT * FROM Win32_Process WHERE ProcessId = " & objShell.Environment("PROCESS")("PROCESSOR_IDENTIFIER"))
isAdmin = False
For Each objItem in colItems
    If InStr(objItem.ExecutablePath, "System32") > 0 Then
        isAdmin = True
    End If
Next'''
    _write(code)

def snippet_multi_choice_menu():
    """Create a multi-choice menu."""
    code = '''choices = Array("Option 1", "Option 2", "Option 3", "Exit")
Do
    menu = "Please select an option:" & vbCrLf
    For i = 0 To UBound(choices)
        menu = menu & (i + 1) & ". " & choices(i) & vbCrLf
    Next
    choice = InputBox(menu, "Menu")
    If IsNumeric(choice) Then
        choice = CInt(choice)
        If choice >= 1 And choice <= UBound(choices) + 1 Then
            WScript.Echo "You selected: " & choices(choice - 1)
            If choice = UBound(choices) + 1 Then Exit Do
        End If
    End If
Loop While True'''
    _write(code)