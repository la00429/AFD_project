"""
DFA (Deterministic Finite Automaton) model and validation.

This module defines the DFA class and validation logic for the DFA simulator.
"""

from typing import Set, Dict, Any
import json


class DFAValidationError(Exception):
    """Raised when DFA validation fails."""
    pass


class SymbolNotInAlphabet(Exception):
    """Raised when a symbol is not in the DFA's alphabet."""
    pass


class DFA:
    """
    Represents a Deterministic Finite Automaton (DFA).
    
    A DFA is defined by:
    - Q: A finite set of states
    - Σ: A finite set of input symbols (alphabet)
    - q₀: The start state (q₀ ∈ Q)
    - F: A set of accept states (F ⊆ Q)
    - δ: A transition function (Q × Σ → Q)
    
    Attributes:
        states (set[str]): Set of states
        alphabet (set[str]): Set of input symbols
        start (str): Start state
        accept (set[str]): Set of accept states
        delta (dict[str, dict[str, str]]): Transition function
    """
    
    def __init__(self, states: Set[str], alphabet: Set[str], start: str, 
                 accept: Set[str], delta: Dict[str, Dict[str, str]]):
        """
        Initialize a DFA.
        
        Args:
            states: Set of states
            alphabet: Set of input symbols
            start: Start state
            accept: Set of accept states
            delta: Transition function mapping (state, symbol) -> next_state
            
        Raises:
            DFAValidationError: If the DFA is invalid
        """
        self.states = states
        self.alphabet = alphabet
        self.start = start
        self.accept = accept
        self.delta = delta
        
        self._validate()
    
    def _validate(self) -> None:
        """
        Validate the DFA definition.
        
        Raises:
            DFAValidationError: If validation fails
        """
        # Check if start state is in states
        if self.start not in self.states:
            raise DFAValidationError(
                f"Start state '{self.start}' is not in states {self.states}"
            )
        
        # Check if all accept states are in states
        invalid_accept = self.accept - self.states
        if invalid_accept:
            raise DFAValidationError(
                f"Accept states {invalid_accept} are not in states {self.states}"
            )
        
        # Check if all states have transitions defined
        for state in self.states:
            if state not in self.delta:
                raise DFAValidationError(
                    f"No transitions defined for state '{state}'"
                )
            
            state_transitions = self.delta[state]
            
            # Check if all symbols have transitions
            for symbol in self.alphabet:
                if symbol not in state_transitions:
                    raise DFAValidationError(
                        f"No transition defined for state '{state}' with symbol '{symbol}'"
                    )
                
                next_state = state_transitions[symbol]
                
                # Check if next state is valid
                if next_state not in self.states:
                    raise DFAValidationError(
                        f"Transition from '{state}' with '{symbol}' leads to invalid state '{next_state}'"
                    )
    
    def is_valid_string(self, string: str) -> bool:
        """
        Check if a string contains only symbols from the alphabet.
        
        Args:
            string: Input string to validate
            
        Returns:
            True if all symbols are in alphabet, False otherwise
        """
        return all(symbol in self.alphabet for symbol in string)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert DFA to dictionary format for JSON serialization.
        
        Returns:
            Dictionary representation of the DFA
        """
        return {
            "states": sorted(list(self.states)),
            "alphabet": sorted(list(self.alphabet)),
            "start": self.start,
            "accept": sorted(list(self.accept)),
            "delta": {state: dict(sorted(transitions.items())) 
                     for state, transitions in sorted(self.delta.items())}
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DFA':
        """
        Create DFA from dictionary format.
        
        Args:
            data: Dictionary representation of the DFA
            
        Returns:
            DFA instance
            
        Raises:
            DFAValidationError: If the data is invalid
        """
        try:
            states = set(data["states"])
            alphabet = set(data["alphabet"])
            start = data["start"]
            accept = set(data["accept"])
            delta = {state: dict(transitions) 
                    for state, transitions in data["delta"].items()}
            
            return cls(states, alphabet, start, accept, delta)
        except KeyError as e:
            raise DFAValidationError(f"Missing required field: {e}")
        except Exception as e:
            raise DFAValidationError(f"Invalid DFA data: {e}")
    
    def __str__(self) -> str:
        """Return string representation of the DFA."""
        return (f"DFA(\n"
                f"  States: {sorted(self.states)}\n"
                f"  Alphabet: {sorted(self.alphabet)}\n"
                f"  Start: {self.start}\n"
                f"  Accept: {sorted(self.accept)}\n"
                f"  Transitions: {self.delta}\n"
                f")")
    
    def __repr__(self) -> str:
        """Return detailed string representation of the DFA."""
        return self.__str__()
