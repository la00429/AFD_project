"""
Tests for the DFA generator module.

This module contains comprehensive tests for string generation
using BFS algorithm.
"""

import pytest
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from domain.models import DFA
from domain.generator import (
    generate_first_n, generate_strings_up_to_length, 
    verify_generated_strings, get_string_generation_summary
)


class TestGenerator:
    """Test cases for the generator module."""
    
    def setup_method(self):
        """Set up test DFA (accepts strings ending in '01')."""
        self.states = {"q0", "q1", "q2"}
        self.alphabet = {"0", "1"}
        self.start = "q0"
        self.accept = {"q2"}
        self.delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q2", "1": "q1"},
            "q2": {"0": "q0", "1": "q1"}
        }
        self.dfa = DFA(self.states, self.alphabet, self.start, self.accept, self.delta)
    
    def test_generate_first_n_basic(self):
        """Test basic string generation."""
        strings = generate_first_n(self.dfa, 5)
        
        assert len(strings) <= 5
        assert all(isinstance(s, str) for s in strings)
        
        # Verify all generated strings are accepted
        assert verify_generated_strings(self.dfa, strings)
        
        # Check that strings are ordered by length
        lengths = [len(s) for s in strings]
        assert lengths == sorted(lengths)
    
    def test_generate_first_n_exactly_10(self):
        """Test generating exactly 10 strings."""
        strings = generate_first_n(self.dfa, 10)
        
        assert len(strings) == 10
        assert verify_generated_strings(self.dfa, strings)
        
        # Check ordering by length
        lengths = [len(s) for s in strings]
        assert lengths == sorted(lengths)
    
    def test_generate_first_n_zero(self):
        """Test generating 0 strings."""
        strings = generate_first_n(self.dfa, 0)
        assert strings == []
    
    def test_generate_first_n_negative(self):
        """Test generating negative number of strings."""
        strings = generate_first_n(self.dfa, -5)
        assert strings == []
    
    def test_generate_first_n_large_number(self):
        """Test generating more strings than possible."""
        # This DFA has infinite language, so should generate the requested number
        strings = generate_first_n(self.dfa, 100)
        assert len(strings) == 100
        assert verify_generated_strings(self.dfa, strings)
    
    def test_generate_strings_up_to_length(self):
        """Test generating strings up to a maximum length."""
        strings = generate_strings_up_to_length(self.dfa, 3)
        
        assert all(len(s) <= 3 for s in strings)
        assert verify_generated_strings(self.dfa, strings)
        
        # Check ordering by length
        lengths = [len(s) for s in strings]
        assert lengths == sorted(lengths)
    
    def test_generate_strings_up_to_length_zero(self):
        """Test generating strings up to length 0."""
        strings = generate_strings_up_to_length(self.dfa, 0)
        
        # Should only contain empty string if start state is accepting
        assert len(strings) == 0  # q0 is not accepting
    
    def test_verify_generated_strings_valid(self):
        """Test verification of valid generated strings."""
        strings = ["01", "001", "101"]
        assert verify_generated_strings(self.dfa, strings) == True
    
    def test_verify_generated_strings_invalid(self):
        """Test verification of invalid generated strings."""
        strings = ["01", "00", "101"]  # "00" is not accepted
        assert verify_generated_strings(self.dfa, strings) == False
    
    def test_verify_generated_strings_empty(self):
        """Test verification of empty string list."""
        assert verify_generated_strings(self.dfa, []) == True
    
    def test_get_string_generation_summary(self):
        """Test string generation summary."""
        summary = get_string_generation_summary(self.dfa, 5)
        
        assert "First" in summary
        assert "valid strings generated:" in summary
        assert "✓ All generated strings verified as valid." in summary
    
    def test_get_string_generation_summary_empty(self):
        """Test summary for DFA with empty language."""
        # Create DFA with no accepting states
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = set()  # No accepting states
        delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"}
        }
        empty_dfa = DFA(states, alphabet, start, accept, delta)
        
        summary = get_string_generation_summary(empty_dfa, 10)
        
        assert "No valid strings found (language is empty)." in summary
    
    def test_single_state_accepting_all(self):
        """Test generation with DFA that accepts all strings."""
        states = {"q0"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q0"}
        delta = {
            "q0": {"0": "q0", "1": "q0"}
        }
        all_dfa = DFA(states, alphabet, start, accept, delta)
        
        strings = generate_first_n(all_dfa, 10)
        
        assert len(strings) == 10
        assert verify_generated_strings(all_dfa, strings)
        
        # Should include empty string
        assert "" in strings
    
    def test_single_symbol_alphabet(self):
        """Test generation with single symbol alphabet."""
        states = {"q0", "q1"}
        alphabet = {"a"}
        start = "q0"
        accept = {"q1"}
        delta = {
            "q0": {"a": "q1"},
            "q1": {"a": "q0"}
        }
        single_dfa = DFA(states, alphabet, start, accept, delta)
        
        strings = generate_first_n(single_dfa, 5)
        
        assert len(strings) == 5
        assert verify_generated_strings(single_dfa, strings)
        
        # Should generate strings like "a", "aaa", "aaaaa", etc.
        assert all(s.count('a') % 2 == 1 for s in strings)  # Odd number of 'a's
    
    def test_lexicographic_ordering(self):
        """Test that strings are ordered lexicographically within same length."""
        # Create DFA that accepts strings with specific patterns
        states = {"q0", "q1", "q2"}
        alphabet = {"a", "b"}
        start = "q0"
        accept = {"q2"}
        delta = {
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q1", "b": "q2"},
            "q2": {"a": "q1", "b": "q2"}
        }
        lex_dfa = DFA(states, alphabet, start, accept, delta)
        
        strings = generate_first_n(lex_dfa, 10)
        
        assert len(strings) >= 2
        
        # Check lexicographic ordering within same length
        lengths = [len(s) for s in strings]
        for i in range(len(lengths) - 1):
            if lengths[i] == lengths[i + 1]:
                assert strings[i] <= strings[i + 1]
    
    def test_complex_dfa_generation(self):
        """Test generation with complex DFA."""
        states = {"q0", "q1", "q2", "q3"}
        alphabet = {"0", "1", "2"}
        start = "q0"
        accept = {"q3"}
        delta = {
            "q0": {"0": "q1", "1": "q2", "2": "q0"},
            "q1": {"0": "q1", "1": "q3", "2": "q0"},
            "q2": {"0": "q3", "1": "q2", "2": "q0"},
            "q3": {"0": "q1", "1": "q2", "2": "q0"}
        }
        complex_dfa = DFA(states, alphabet, start, accept, delta)
        
        strings = generate_first_n(complex_dfa, 15)
        
        assert len(strings) == 15
        assert verify_generated_strings(complex_dfa, strings)
        
        # Check ordering
        lengths = [len(s) for s in strings]
        assert lengths == sorted(lengths)
    
    def test_generation_with_empty_string(self):
        """Test generation when empty string is accepted."""
        states = {"q0"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q0"}
        delta = {
            "q0": {"0": "q0", "1": "q0"}
        }
        epsilon_dfa = DFA(states, alphabet, start, accept, delta)
        
        strings = generate_first_n(epsilon_dfa, 5)
        
        assert len(strings) == 5
        assert "" in strings  # Empty string should be first
        assert strings[0] == ""  # Should be first
    
    def test_generation_performance(self):
        """Test that generation completes in reasonable time."""
        import time
        
        start_time = time.time()
        strings = generate_first_n(self.dfa, 50)
        end_time = time.time()
        
        assert len(strings) == 50
        assert (end_time - start_time) < 1.0  # Should complete in under 1 second
