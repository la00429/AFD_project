"""
JSON I/O operations for DFA persistence.

This module provides functionality to save and load DFA definitions
to/from JSON files in a human-readable format.
"""

import json
import os
from typing import Optional
from .models import DFA, DFAValidationError


def save_dfa(dfa: DFA, path: str) -> None:
    """
    Save a DFA to a JSON file.
    
    Args:
        dfa: The DFA to save
        path: File path where to save the DFA
        
    Raises:
        IOError: If the file cannot be written
        DFAValidationError: If the DFA is invalid
    """
    try:
        # Convert DFA to dictionary format
        dfa_dict = dfa.to_dict()
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        # Write to JSON file with pretty formatting
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(dfa_dict, f, indent=2, ensure_ascii=False)
            
    except Exception as e:
        raise IOError(f"Failed to save DFA to {path}: {e}")


def load_dfa(path: str) -> DFA:
    """
    Load a DFA from a JSON file.
    
    Args:
        path: File path to load the DFA from
        
    Returns:
        The loaded DFA instance
        
    Raises:
        IOError: If the file cannot be read
        DFAValidationError: If the JSON data is invalid or DFA is malformed
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return DFA.from_dict(data)
        
    except FileNotFoundError:
        raise IOError(f"File not found: {path}")
    except json.JSONDecodeError as e:
        raise IOError(f"Invalid JSON format in {path}: {e}")
    except Exception as e:
        raise IOError(f"Failed to load DFA from {path}: {e}")


def validate_json_file(path: str) -> bool:
    """
    Validate that a JSON file contains a valid DFA definition.
    
    Args:
        path: Path to the JSON file to validate
        
    Returns:
        True if valid, False otherwise
    """
    try:
        load_dfa(path)
        return True
    except Exception:
        return False


def get_dfa_info(path: str) -> Optional[dict]:
    """
    Get basic information about a DFA from a JSON file without loading it.
    
    Args:
        path: Path to the JSON file
        
    Returns:
        Dictionary with DFA information or None if file is invalid
    """
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return {
            'states_count': len(data.get('states', [])),
            'alphabet_size': len(data.get('alphabet', [])),
            'start_state': data.get('start', ''),
            'accept_states_count': len(data.get('accept', [])),
            'transitions_count': sum(len(transitions) for transitions in data.get('delta', {}).values())
        }
    except Exception:
        return None


def create_example_dfa() -> DFA:
    """
    Create an example DFA that accepts strings ending in "01".
    
    Returns:
        DFA instance for the example
    """
    states = {"q0", "q1", "q2"}
    alphabet = {"0", "1"}
    start = "q0"
    accept = {"q2"}
    delta = {
        "q0": {"0": "q1", "1": "q0"},
        "q1": {"0": "q1", "1": "q2"},
        "q2": {"0": "q1", "1": "q0"}
    }
    
    return DFA(states, alphabet, start, accept, delta)


def save_example_dfa(path: str) -> None:
    """
    Save the example DFA to a JSON file.
    
    Args:
        path: Path where to save the example DFA
    """
    example_dfa = create_example_dfa()
    save_dfa(example_dfa, path)


def get_json_format_description() -> str:
    """
    Get a description of the JSON format for DFA files.
    
    Returns:
        String description of the JSON format
    """
    return """
DFA JSON Format:
{
  "states": ["q0", "q1", "q2"],           // Array of state names
  "alphabet": ["0", "1"],                 // Array of input symbols
  "start": "q0",                          // Start state name
  "accept": ["q2"],                       // Array of accept state names
  "delta": {                              // Transition function
    "q0": {"0": "q0", "1": "q1"},         // From q0: 0->q0, 1->q1
    "q1": {"0": "q2", "1": "q1"},         // From q1: 0->q2, 1->q1
    "q2": {"0": "q0", "1": "q1"}          // From q2: 0->q0, 1->q1
  }
}

Requirements:
- All states in "states" must be defined
- Start state must be in "states"
- Accept states must be in "states"
- For each state and each symbol, there must be a transition defined
- Transition targets must be valid states
"""
