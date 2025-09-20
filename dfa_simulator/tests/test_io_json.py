"""
Tests for the JSON I/O module.

This module contains comprehensive tests for saving and loading
DFA definitions to/from JSON files.
"""

import pytest
import sys
import os
import json
import tempfile

# Add the project root to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from domain.models import DFA, DFAValidationError
from domain.io_json import (
    save_dfa, load_dfa, validate_json_file, get_dfa_info,
    create_example_dfa, save_example_dfa, get_json_format_description
)


class TestIOJSON:
    """Test cases for the JSON I/O module."""
    
    def setup_method(self):
        """Set up test DFA."""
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
    
    def test_save_dfa_success(self):
        """Test successful DFA saving."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            save_dfa(self.dfa, temp_path)
            
            # Verify file was created and contains valid JSON
            assert os.path.exists(temp_path)
            
            with open(temp_path, 'r') as f:
                data = json.load(f)
            
            assert data['states'] == ["q0", "q1", "q2"]
            assert data['alphabet'] == ["0", "1"]
            assert data['start'] == "q0"
            assert data['accept'] == ["q2"]
            assert 'delta' in data
            
        finally:
            os.unlink(temp_path)
    
    def test_save_dfa_nonexistent_directory(self):
        """Test saving to nonexistent directory."""
        nonexistent_path = "/nonexistent/path/dfa.json"
        
        with pytest.raises(IOError, match="Failed to save DFA"):
            save_dfa(self.dfa, nonexistent_path)
    
    def test_load_dfa_success(self):
        """Test successful DFA loading."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            # Save DFA first
            save_dfa(self.dfa, temp_path)
            
            # Load it back
            loaded_dfa = load_dfa(temp_path)
            
            assert loaded_dfa.states == self.dfa.states
            assert loaded_dfa.alphabet == self.dfa.alphabet
            assert loaded_dfa.start == self.dfa.start
            assert loaded_dfa.accept == self.dfa.accept
            assert loaded_dfa.delta == self.dfa.delta
            
        finally:
            os.unlink(temp_path)
    
    def test_load_dfa_nonexistent_file(self):
        """Test loading nonexistent file."""
        nonexistent_path = "/nonexistent/dfa.json"
        
        with pytest.raises(IOError, match="File not found"):
            load_dfa(nonexistent_path)
    
    def test_load_dfa_invalid_json(self):
        """Test loading invalid JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
            f.write("invalid json content")
        
        try:
            with pytest.raises(IOError, match="Invalid JSON format"):
                load_dfa(temp_path)
        finally:
            os.unlink(temp_path)
    
    def test_load_dfa_invalid_structure(self):
        """Test loading JSON with invalid DFA structure."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
            json.dump({"invalid": "structure"}, f)
        
        try:
            with pytest.raises(IOError, match="Failed to load DFA"):
                load_dfa(temp_path)
        finally:
            os.unlink(temp_path)
    
    def test_load_dfa_missing_fields(self):
        """Test loading JSON with missing required fields."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
            json.dump({
                "states": ["q0", "q1"],
                "alphabet": ["0", "1"],
                "start": "q0"
                # Missing "accept" and "delta"
            }, f)
        
        try:
            with pytest.raises(IOError, match="Failed to load DFA"):
                load_dfa(temp_path)
        finally:
            os.unlink(temp_path)
    
    def test_validate_json_file_valid(self):
        """Test validation of valid JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            save_dfa(self.dfa, temp_path)
            assert validate_json_file(temp_path) == True
        finally:
            os.unlink(temp_path)
    
    def test_validate_json_file_invalid(self):
        """Test validation of invalid JSON file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
            f.write("invalid json")
        
        try:
            assert validate_json_file(temp_path) == False
        finally:
            os.unlink(temp_path)
    
    def test_get_dfa_info_valid(self):
        """Test getting DFA info from valid file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            save_dfa(self.dfa, temp_path)
            info = get_dfa_info(temp_path)
            
            assert info is not None
            assert info['states_count'] == 3
            assert info['alphabet_size'] == 2
            assert info['start_state'] == 'q0'
            assert info['accept_states_count'] == 1
            assert info['transitions_count'] == 6
        finally:
            os.unlink(temp_path)
    
    def test_get_dfa_info_invalid(self):
        """Test getting DFA info from invalid file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
            f.write("invalid json")
        
        try:
            info = get_dfa_info(temp_path)
            assert info is None
        finally:
            os.unlink(temp_path)
    
    def test_create_example_dfa(self):
        """Test creating example DFA."""
        example_dfa = create_example_dfa()
        
        assert isinstance(example_dfa, DFA)
        assert example_dfa.states == {"q0", "q1", "q2"}
        assert example_dfa.alphabet == {"0", "1"}
        assert example_dfa.start == "q0"
        assert example_dfa.accept == {"q2"}
        
        # Verify it accepts strings ending in "01"
        from domain.evaluator import evaluate
        accepted, _ = evaluate(example_dfa, "01")
        assert accepted == True
        
        accepted, _ = evaluate(example_dfa, "001")
        assert accepted == True
        
        accepted, _ = evaluate(example_dfa, "00")
        assert accepted == False
    
    def test_save_example_dfa(self):
        """Test saving example DFA."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            save_example_dfa(temp_path)
            
            # Load and verify
            loaded_dfa = load_dfa(temp_path)
            assert isinstance(loaded_dfa, DFA)
            assert loaded_dfa.accept == {"q2"}
            
        finally:
            os.unlink(temp_path)
    
    def test_get_json_format_description(self):
        """Test getting JSON format description."""
        description = get_json_format_description()
        
        assert isinstance(description, str)
        assert "DFA JSON Format:" in description
        assert "states" in description
        assert "alphabet" in description
        assert "start" in description
        assert "accept" in description
        assert "delta" in description
        assert "Requirements:" in description
    
    def test_round_trip_complex_dfa(self):
        """Test save/load round trip with complex DFA."""
        # Create complex DFA
        states = {"q0", "q1", "q2", "q3"}
        alphabet = {"a", "b", "c"}
        start = "q0"
        accept = {"q2", "q3"}
        delta = {
            "q0": {"a": "q1", "b": "q2", "c": "q0"},
            "q1": {"a": "q3", "b": "q0", "c": "q1"},
            "q2": {"a": "q0", "b": "q3", "c": "q2"},
            "q3": {"a": "q2", "b": "q1", "c": "q3"}
        }
        complex_dfa = DFA(states, alphabet, start, accept, delta)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            # Save and load
            save_dfa(complex_dfa, temp_path)
            loaded_dfa = load_dfa(temp_path)
            
            # Verify all properties
            assert loaded_dfa.states == complex_dfa.states
            assert loaded_dfa.alphabet == complex_dfa.alphabet
            assert loaded_dfa.start == complex_dfa.start
            assert loaded_dfa.accept == complex_dfa.accept
            assert loaded_dfa.delta == complex_dfa.delta
            
        finally:
            os.unlink(temp_path)
    
    def test_json_sorting(self):
        """Test that JSON output is properly sorted."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            save_dfa(self.dfa, temp_path)
            
            with open(temp_path, 'r') as f:
                data = json.load(f)
            
            # Check that arrays are sorted
            assert data['states'] == sorted(data['states'])
            assert data['alphabet'] == sorted(data['alphabet'])
            assert data['accept'] == sorted(data['accept'])
            
            # Check that delta keys are sorted
            assert list(data['delta'].keys()) == sorted(data['delta'].keys())
            
            # Check that transition symbols are sorted
            for state, transitions in data['delta'].items():
                assert list(transitions.keys()) == sorted(transitions.keys())
            
        finally:
            os.unlink(temp_path)
