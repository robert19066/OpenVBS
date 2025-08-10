"""
OpenVBS Framework

A Python toolkit for generating and executing VBScript (.vbs) files.

Quick Example:
--------------
from openvbs import define_variable, message_prompt, execute_vbs, clear_vbs

clear_vbs()
define_variable("x", 42)
message_prompt("Hello from OpenVBS!")
execute_vbs()

Modules:
--------
compiler  - Functions for generating VBScript commands.
runner    - Utilities for executing VBScript files.
package   - Functions for packaging VBScript files into .exe files.
"""

from .main import (
    define_variable,
    const_variable,
    do_while,         # Use do_while instead of do_while_false / do_while_true
    if_else,
    on_event,
    define_function,
    message_prompt,
    input_prompt,
    is_empty,
    is_null,
    create_object,
    is_object,
    is_numeric,
    type_name,
    clear_vbs,
)

from .runner import execute_vbs, VBS_OUTPUT_PATH  # <- add VBS_OUTPUT_PATH here!

__all__ = [
    "define_variable",
    "const_variable",
    "clear_vbs",
    "do_while",
    "if_else",
    "on_event",
    "define_function",
    "message_prompt",
    "input_prompt",
    "is_empty",
    "is_null",
    "create_object",
    "is_object",
    "is_numeric",
    "type_name",
    "execute_vbs",
    "VBS_OUTPUT_PATH",   # <- add here too!
]
