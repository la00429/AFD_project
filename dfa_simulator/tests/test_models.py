"""
Tests for the DFA models module.

This module contains comprehensive tests for DFA creation, validation,
and basic operations.
"""

import pytest
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from domain.models import DFA, DFAValidationError


class TestDFA:
    """Test cases for the DFA class."""
    
    def test_valid_dfa_creation(self):
        """Test creating a valid DFA."""
        states = {"q0", "q1", "q2"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q2"}
        delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q2", "1": "q1"},
            "q2": {"0": "q0", "1": "q1"}
        }
        
        dfa = DFA(states, alphabet, start, accept, delta)
        
        assert dfa.states == states
        assert dfa.alphabet == alphabet
        assert dfa.start == start
        assert dfa.accept == accept
        assert dfa.delta == delta
    
    def test_invalid_start_state(self):
        """Test DFA with invalid start state."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q2"  # Not in states
        accept = {"q1"}
        delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"}
        }
        
        with pytest.raises(DFAValidationError, match="Start state 'q2' is not in states"):
            DFA(states, alphabet, start, accept, delta)
    
    def test_invalid_accept_states(self):
        """Test DFA with invalid accept states."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q2"}  # Not in states
        delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"}
        }
        
        with pytest.raises(DFAValidationError, match="Accept states {'q2'} are not in states"):
            DFA(states, alphabet, start, accept, delta)
    
    def test_missing_transition_state(self):
        """Test DFA with missing transition state."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q1"}
        delta = {
            "q0": {"0": "q0", "1": "q1"}
            # Missing q1 transitions
        }
        
        with pytest.raises(DFAValidationError, match="No transitions defined for state 'q1'"):
            DFA(states, alphabet, start, accept, delta)
    
    def test_missing_transition_symbol(self):
        """Test DFA with missing transition symbol."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q1"}
        delta = {
            "q0": {"0": "q0"},  # Missing symbol "1"
            "q1": {"0": "q0", "1": "q1"}
        }
        
        with pytest.raises(DFAValidationError, match="No transition defined for state 'q0' with symbol '1'"):
            DFA(states, alphabet, start, accept, delta)
    
    def test_invalid_transition_target(self):
        """Test DFA with invalid transition target."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q1"}
        delta = {
            "q0": {"0": "q0", "1": "q2"},  # q2 is not in states
            "q1": {"0": "q0", "1": "q1"}
        }
        
        with pytest.raises(DFAValidationError, match="Transition from 'q0' with '1' leads to invalid state 'q2'"):
            DFA(states, alphabet, start, accept, delta)
    
    def test_is_valid_string(self):
        """Test string validation against alphabet."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q1"}
        delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"}
        }
        
        dfa = DFA(states, alphabet, start, accept, delta)
        
        assert dfa.is_valid_string("01") == True
        assert dfa.is_valid_string("1100") == True
        assert dfa.is_valid_string("") == True
        assert dfa.is_valid_string("2") == False
        assert dfa.is_valid_string("012") == False
        assert dfa.is_valid_string("a") == False
    
    def test_to_dict(self):
        """Test DFA to dictionary conversion."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q1"}
        delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"}
        }
        
        dfa = DFA(states, alphabet, start, accept, delta)
        dfa_dict = dfa.to_dict()
        
        expected = {
            "states": ["q0", "q1"],
            "alphabet": ["0", "1"],
            "start": "q0",
            "accept": ["q1"],
            "delta": {
                "q0": {"0": "q0", "1": "q1"},
                "q1": {"0": "q0", "1": "q1"}
            }
        }
        
        assert dfa_dict == expected
    
    def test_from_dict(self):
        """Test DFA creation from dictionary."""
        dfa_dict = {
            "states": ["q0", "q1"],
            "alphabet": ["0", "1"],
            "start": "q0",
            "accept": ["q1"],
            "delta": {
                "q0": {"0": "q0", "1": "q1"},
                "q1": {"0": "q0", "1": "q1"}
            }
        }
        
        dfa = DFA.from_dict(dfa_dict)
        
        assert dfa.states == {"q0", "q1"}
        assert dfa.alphabet == {"0", "1"}
        assert dfa.start == "q0"
        assert dfa.accept == {"q1"}
        assert dfa.delta == {"q0": {"0": "q0", "1": "q1"}, "q1": {"0": "q0", "1": "q1"}}
    
    def test_from_dict_invalid(self):
        """Test DFA creation from invalid dictionary."""
        # Missing required field
        dfa_dict = {
            "states": ["q0", "q1"],
            "alphabet": ["0", "1"],
            "start": "q0",
            # Missing "accept"
            "delta": {
                "q0": {"0": "q0", "1": "q1"},
                "q1": {"0": "q0", "1": "q1"}
            }
        }
        
        with pytest.raises(DFAValidationError, match="Missing required field"):
            DFA.from_dict(dfa_dict)
    
    def test_str_representation(self):
        """Test string representation of DFA."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q1"}
        delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"}
        }
        
        dfa = DFA(states, alphabet, start, accept, delta)
        dfa_str = str(dfa)
        
        assert "DFA(" in dfa_str
        assert "States:" in dfa_str
        assert "Alphabet:" in dfa_str
        assert "Start:" in dfa_str
        assert "Accept:" in dfa_str
        assert "Transitions:" in dfa_str
    
    def test_empty_alphabet_dfa(self):
        """Test DFA with empty alphabet (only epsilon)."""
        states = {"q0"}
        alphabet = set()  # Empty alphabet
        start = "q0"
        accept = {"q0"}
        delta = {}  # No transitions needed for empty alphabet
        
        dfa = DFA(states, alphabet, start, accept, delta)
        
        assert dfa.states == {"q0"}
        assert dfa.alphabet == set()
        assert dfa.start == "q0"
        assert dfa.accept == {"q0"}
        assert dfa.delta == {}
    
    def test_single_state_dfa(self):
        """Test DFA with single state."""
        states = {"q0"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q0"}
        delta = {
            "q0": {"0": "q0", "1": "q0"}
        }
        
        dfa = DFA(states, alphabet, start, accept, delta)
        
        assert dfa.states == {"q0"}
        assert dfa.alphabet == {"0", "1"}
        assert dfa.start == "q0"
        assert dfa.accept == {"q0"}
        assert dfa.delta == {"q0": {"0": "q0", "1": "q0"}}
