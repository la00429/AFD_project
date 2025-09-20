"""
Tests for the DFA evaluator module.

This module contains comprehensive tests for string evaluation
and trace generation.
"""

import pytest
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from domain.models import DFA, SymbolNotInAlphabet
from domain.evaluator import evaluate, get_evaluation_summary, get_simple_result


class TestEvaluator:
    """Test cases for the evaluator module."""
    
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
    
    def test_accept_valid_string(self):
        """Test accepting a valid string."""
        accepted, trace = evaluate(self.dfa, "01")
        
        assert accepted == True
        assert len(trace) == 2
        assert "From (q0) with '0' → (q0)" in trace
        assert "From (q0) with '1' → (q1)" in trace
    
    def test_reject_invalid_string(self):
        """Test rejecting an invalid string."""
        accepted, trace = evaluate(self.dfa, "00")
        
        assert accepted == False
        assert len(trace) == 2
        assert "From (q0) with '0' → (q0)" in trace
        assert "From (q0) with '0' → (q0)" in trace
    
    def test_empty_string(self):
        """Test evaluation of empty string."""
        accepted, trace = evaluate(self.dfa, "")
        
        assert accepted == False  # q0 is not accepting
        assert len(trace) == 1
        assert "Empty string - starting and ending in state (q0)" in trace
    
    def test_long_string(self):
        """Test evaluation of a longer string."""
        accepted, trace = evaluate(self.dfa, "1101")
        
        assert accepted == True
        assert len(trace) == 4
        assert "From (q0) with '1' → (q1)" in trace
        assert "From (q1) with '1' → (q1)" in trace
        assert "From (q1) with '0' → (q2)" in trace
        assert "From (q2) with '1' → (q1)" in trace
    
    def test_invalid_symbol(self):
        """Test evaluation with invalid symbol."""
        with pytest.raises(SymbolNotInAlphabet, match="String contains symbols not in alphabet"):
            evaluate(self.dfa, "2")
    
    def test_multiple_invalid_symbols(self):
        """Test evaluation with multiple invalid symbols."""
        with pytest.raises(SymbolNotInAlphabet, match="String contains symbols not in alphabet"):
            evaluate(self.dfa, "01a2b")
    
    def test_get_evaluation_summary_accepted(self):
        """Test evaluation summary for accepted string."""
        summary = get_evaluation_summary(self.dfa, "01")
        
        assert "Evaluation of '01':" in summary
        assert "From (q0) with '0' → (q0)" in summary
        assert "From (q0) with '1' → (q1)" in summary
        assert "✓ ACCEPTED - String is in the language" in summary
    
    def test_get_evaluation_summary_rejected(self):
        """Test evaluation summary for rejected string."""
        summary = get_evaluation_summary(self.dfa, "00")
        
        assert "Evaluation of '00':" in summary
        assert "✗ REJECTED - String is not in the language" in summary
    
    def test_get_evaluation_summary_error(self):
        """Test evaluation summary for invalid string."""
        summary = get_evaluation_summary(self.dfa, "2")
        
        assert "ERROR:" in summary
        assert "String contains symbols not in alphabet" in summary
    
    def test_get_simple_result_accepted(self):
        """Test simple result for accepted string."""
        result = get_simple_result(self.dfa, "01")
        assert result == "ACCEPTED"
    
    def test_get_simple_result_rejected(self):
        """Test simple result for rejected string."""
        result = get_simple_result(self.dfa, "00")
        assert result == "REJECTED"
    
    def test_get_simple_result_error(self):
        """Test simple result for invalid string."""
        result = get_simple_result(self.dfa, "2")
        assert "ERROR:" in result
    
    def test_single_state_dfa(self):
        """Test evaluation with single state DFA."""
        states = {"q0"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = {"q0"}
        delta = {
            "q0": {"0": "q0", "1": "q0"}
        }
        single_dfa = DFA(states, alphabet, start, accept, delta)
        
        # This DFA accepts all strings
        accepted, trace = evaluate(single_dfa, "01")
        assert accepted == True
        
        accepted, trace = evaluate(single_dfa, "")
        assert accepted == True
        assert "Empty string - starting and ending in state (q0)" in trace
    
    def test_no_accepting_states(self):
        """Test evaluation with DFA that has no accepting states."""
        states = {"q0", "q1"}
        alphabet = {"0", "1"}
        start = "q0"
        accept = set()  # No accepting states
        delta = {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q0", "1": "q1"}
        }
        no_accept_dfa = DFA(states, alphabet, start, accept, delta)
        
        accepted, trace = evaluate(no_accept_dfa, "01")
        assert accepted == False
        
        accepted, trace = evaluate(no_accept_dfa, "")
        assert accepted == False
    
    def test_complex_transitions(self):
        """Test evaluation with complex transition patterns."""
        states = {"q0", "q1", "q2", "q3"}
        alphabet = {"a", "b"}
        start = "q0"
        accept = {"q3"}
        delta = {
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q3", "b": "q0"},
            "q2": {"a": "q2", "b": "q3"},
            "q3": {"a": "q1", "b": "q2"}
        }
        complex_dfa = DFA(states, alphabet, start, accept, delta)
        
        accepted, trace = evaluate(complex_dfa, "aa")
        assert accepted == True
        assert len(trace) == 2
        assert "From (q0) with 'a' → (q1)" in trace
        assert "From (q1) with 'a' → (q3)" in trace
        
        accepted, trace = evaluate(complex_dfa, "bb")
        assert accepted == True
        assert len(trace) == 2
        assert "From (q0) with 'b' → (q2)" in trace
        assert "From (q2) with 'b' → (q3)" in trace
    
    def test_trace_order(self):
        """Test that trace shows transitions in correct order."""
        accepted, trace = evaluate(self.dfa, "101")
        
        assert len(trace) == 3
        # Check that transitions are in the correct order
        assert "From (q0) with '1' → (q1)" == trace[0]
        assert "From (q1) with '0' → (q2)" == trace[1]
        assert "From (q2) with '1' → (q1)" == trace[2]
