"""
DFA string generation using BFS.

This module provides functionality to generate the first N valid strings
of a DFA's language, ordered from shortest to longest.
"""

from typing import List, Set, Tuple, Deque
from collections import deque
from .models import DFA
from .evaluator import evaluate


def generate_first_n(dfa: DFA, n: int = 10) -> List[str]:
    """
    Generate the first N valid strings of the DFA's language using BFS.
    
    Uses breadth-first search to explore strings by length, ensuring that
    shorter strings are found before longer ones. Within each length,
    strings are ordered lexicographically by the alphabet.
    
    Args:
        dfa: The DFA to generate strings for
        n: Number of valid strings to generate (default: 10)
        
    Returns:
        List of the first n valid strings, ordered from shortest to longest
        
    Example:
        >>> dfa = DFA(...)  # DFA that accepts strings ending in "01"
        >>> strings = generate_first_n(dfa, 5)
        >>> print(strings)
        ['01', '001', '101', '0001', '1001']
    """
    if n <= 0:
        return []
    
    valid_strings = []
    visited: Set[str] = set()
    queue: Deque[Tuple[str, str]] = deque()  # (current_state, current_string)
    
    # Start BFS from the start state with empty string
    queue.append((dfa.start, ""))
    visited.add(("", dfa.start))  # Track (string, state) pairs
    
    # Check if empty string is accepted
    if dfa.start in dfa.accept:
        valid_strings.append("")
        if len(valid_strings) >= n:
            return valid_strings[:n]
    
    # BFS to find valid strings
    while queue and len(valid_strings) < n:
        current_state, current_string = queue.popleft()
        
        # Try each symbol in the alphabet
        for symbol in sorted(dfa.alphabet):  # Lexicographic order
            next_state = dfa.delta[current_state][symbol]
            next_string = current_string + symbol
            
            # Create state identifier for visited tracking
            state_key = (next_string, next_state)
            
            if state_key not in visited:
                visited.add(state_key)
                queue.append((next_state, next_string))
                
                # Check if this string is accepted
                if next_state in dfa.accept:
                    valid_strings.append(next_string)
                    if len(valid_strings) >= n:
                        break
        
        if len(valid_strings) >= n:
            break
    
    return valid_strings[:n]


def generate_strings_up_to_length(dfa: DFA, max_length: int) -> List[str]:
    """
    Generate all valid strings up to a maximum length.
    
    Args:
        dfa: The DFA to generate strings for
        max_length: Maximum length of strings to generate
        
    Returns:
        List of all valid strings up to max_length, ordered by length
    """
    valid_strings = []
    visited: Set[str] = set()
    queue: Deque[Tuple[str, str]] = deque()
    
    queue.append((dfa.start, ""))
    visited.add(("", dfa.start))
    
    # Check empty string
    if dfa.start in dfa.accept:
        valid_strings.append("")
    
    while queue:
        current_state, current_string = queue.popleft()
        
        # Skip if we've reached max length
        if len(current_string) >= max_length:
            continue
        
        for symbol in sorted(dfa.alphabet):
            next_state = dfa.delta[current_state][symbol]
            next_string = current_string + symbol
            
            if len(next_string) <= max_length:
                state_key = (next_string, next_state)
                
                if state_key not in visited:
                    visited.add(state_key)
                    queue.append((next_state, next_string))
                    
                    if next_state in dfa.accept:
                        valid_strings.append(next_string)
    
    return valid_strings


def verify_generated_strings(dfa: DFA, strings: List[str]) -> bool:
    """
    Verify that all generated strings are actually accepted by the DFA.
    
    Args:
        dfa: The DFA to verify against
        strings: List of strings to verify
        
    Returns:
        True if all strings are accepted, False otherwise
    """
    for string in strings:
        try:
            accepted, _ = evaluate(dfa, string)
            if not accepted:
                return False
        except Exception:
            return False
    return True


def get_string_generation_summary(dfa: DFA, n: int = 10) -> str:
    """
    Get a formatted summary of string generation.
    
    Args:
        dfa: The DFA to generate strings for
        n: Number of strings to generate
        
    Returns:
        Formatted string summary of the generation process
    """
    try:
        strings = generate_first_n(dfa, n)
        
        summary = f"First {len(strings)} valid strings generated:\n"
        summary += "=" * (len(summary) - 1) + "\n"
        
        if not strings:
            summary += "No valid strings found (language is empty)."
        else:
            for i, string in enumerate(strings, 1):
                # Show empty string as ε (epsilon)
                display_string = "ε" if string == "" else f"'{string}'"
                summary += f"{i:2d}. {display_string} (length: {len(string)})\n"
        
        # Verify the results
        if strings and verify_generated_strings(dfa, strings):
            summary += "\n✓ All generated strings verified as valid."
        elif strings:
            summary += "\n⚠ Warning: Some generated strings may not be valid."
        
        return summary
        
    except Exception as e:
        return f"ERROR: Failed to generate strings: {e}"
