"""
DFA string evaluation with step-by-step trace.

This module provides functionality to evaluate strings against a DFA
and generate detailed traces of the computation.
"""

from typing import List, Tuple
from .models import DFA, SymbolNotInAlphabet


def evaluate(dfa: DFA, string: str) -> Tuple[bool, List[str]]:
    """
    Evaluate a string against a DFA and return the result with trace.
    
    Args:
        dfa: The DFA to evaluate against
        string: Input string to evaluate
        
    Returns:
        Tuple of (accepted, trace) where:
        - accepted: True if string is accepted, False otherwise
        - trace: List of step descriptions showing the computation path
        
    Raises:
        SymbolNotInAlphabet: If string contains symbols not in DFA's alphabet
        
    Example:
        >>> dfa = DFA(...)
        >>> accepted, trace = evaluate(dfa, "101")
        >>> print(trace)
        ["From (q0) with '1' → (q1)", 
         "From (q1) with '0' → (q2)", 
         "From (q2) with '1' → (q1)"]
    """
    if not dfa.is_valid_string(string):
        invalid_symbols = [symbol for symbol in string if symbol not in dfa.alphabet]
        raise SymbolNotInAlphabet(
            f"String contains symbols not in alphabet: {invalid_symbols}"
        )
    
    trace = []
    current_state = dfa.start
    
    # Handle empty string case
    if not string:
        trace.append(f"Empty string - starting and ending in state ({current_state})")
        return current_state in dfa.accept, trace
    
    # Process each symbol in the string
    for i, symbol in enumerate(string):
        next_state = dfa.delta[current_state][symbol]
        trace.append(f"From ({current_state}) with '{symbol}' → ({next_state})")
        current_state = next_state
    
    # Check if final state is accepting
    accepted = current_state in dfa.accept
    
    return accepted, trace


def get_evaluation_summary(dfa: DFA, string: str) -> str:
    """
    Get a formatted summary of the evaluation result.
    
    Args:
        dfa: The DFA to evaluate against
        string: Input string to evaluate
        
    Returns:
        Formatted string summary of the evaluation
        
    Raises:
        SymbolNotInAlphabet: If string contains symbols not in DFA's alphabet
    """
    try:
        accepted, trace = evaluate(dfa, string)
        
        summary = f"Evaluation of '{string}':\n"
        summary += "=" * (len(summary) - 1) + "\n"
        
        for step in trace:
            summary += step + "\n"
        
        summary += "\n"
        if accepted:
            summary += "✓ ACCEPTED - String is in the language"
        else:
            summary += "✗ REJECTED - String is not in the language"
        
        return summary
        
    except SymbolNotInAlphabet as e:
        return f"ERROR: {e}"
    except Exception as e:
        return f"ERROR: Unexpected error during evaluation: {e}"


def get_simple_result(dfa: DFA, string: str) -> str:
    """
    Get a simple accept/reject result without detailed trace.
    
    Args:
        dfa: The DFA to evaluate against
        string: Input string to evaluate
        
    Returns:
        "ACCEPTED" or "REJECTED" or error message
        
    Raises:
        SymbolNotInAlphabet: If string contains symbols not in DFA's alphabet
    """
    try:
        accepted, _ = evaluate(dfa, string)
        return "ACCEPTED" if accepted else "REJECTED"
    except SymbolNotInAlphabet as e:
        return f"ERROR: {e}"
    except Exception as e:
        return f"ERROR: {e}"
