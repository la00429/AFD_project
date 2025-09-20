# DFA Simulator

An interactive Deterministic Finite Automaton (DFA) simulator built with Python 3.11+ and Tkinter. This application allows you to define, visualize, and analyze DFAs through an intuitive graphical user interface.

## Features

- **Interactive DFA Definition**: Define DFAs through a user-friendly GUI with validation
- **String Evaluation**: Evaluate input strings with detailed step-by-step traces
- **String Generation**: Automatically generate the first N valid strings using BFS
- **JSON Persistence**: Save and load DFA definitions in human-readable JSON format
- **Example DFA**: Included example DFA that accepts strings ending in "01"
- **Comprehensive Testing**: Full test suite with pytest

## Installation and Setup

### Prerequisites

- Python 3.11 or higher
- tkinter (usually included with Python)
- pytest (for running tests)

### Installation

1. Clone or download this repository
2. Navigate to the project directory:
   ```bash
   cd dfa_simulator
   ```

3. Install pytest for testing (optional):
   ```bash
   pip install pytest
   ```

### Running the Application

To start the DFA Simulator:

```bash
python app.py
```

The application will open in a new window with the main GUI interface.

## Usage

### Main Interface

The application features a tabbed interface with four main sections:

#### 1. Define DFA
- **States**: Define the set of states Q
- **Alphabet**: Define the input alphabet Σ
- **Start State**: Select the initial state q₀
- **Accept States**: Choose the set of accepting states F
- **Transitions**: Define the transition function δ

#### 2. Evaluate String
- Enter any string in the input field
- Click "Evaluate" to see a step-by-step trace
- View the final result (ACCEPTED/REJECTED)

#### 3. Generate Strings
- Specify the number of strings to generate
- Click "Generate" to create valid strings using BFS
- View strings ordered from shortest to longest

#### 4. Save/Load
- Save your DFA definitions to JSON files
- Load existing DFA definitions
- View JSON format documentation

### Example Usage

1. **Load Example DFA**:
   - Go to File → Load Example
   - This loads a DFA that accepts strings ending in "01"

2. **Evaluate Strings**:
   - In the "Evaluate String" tab, try strings like:
     - "01" → ACCEPTED
     - "001" → ACCEPTED  
     - "00" → REJECTED
     - "11" → REJECTED

3. **Generate Valid Strings**:
   - In the "Generate Strings" tab, click "Generate"
   - See the first 10 valid strings: "01", "001", "101", "0001", "1001", etc.

## JSON Format

DFA definitions are saved in the following JSON format:

```json
{
  "states": ["q0", "q1", "q2"],
  "alphabet": ["0", "1"],
  "start": "q0",
  "accept": ["q2"],
  "delta": {
    "q0": {"0": "q0", "1": "q1"},
    "q1": {"0": "q2", "1": "q1"},
    "q2": {"0": "q0", "1": "q1"}
  }
}
```

### JSON Format Requirements

- `states`: Array of state names (strings)
- `alphabet`: Array of input symbols (strings)
- `start`: Start state name (must be in states)
- `accept`: Array of accepting state names (must be subset of states)
- `delta`: Transition function as nested object
  - Keys are state names
  - Values are objects mapping symbols to next states
  - Must be complete: every (state, symbol) pair must have a transition

## Project Structure

```
dfa_simulator/
├── app.py                 # Main entry point
├── domain/                # Core domain logic
│   ├── models.py         # DFA class and validation
│   ├── evaluator.py      # String evaluation with traces
│   ├── generator.py      # String generation using BFS
│   └── io_json.py        # JSON save/load functionality
├── ui/                   # User interface
│   ├── main_view.py      # Main GUI window
│   └── dialogs.py        # Helper dialogs
├── examples/             # Example DFA files
│   └── dfa_ends_with_01.json
├── tests/                # Test suite
│   ├── test_models.py
│   ├── test_evaluator.py
│   ├── test_generator.py
│   ├── test_io_json.py
│   └── __init__.py
└── README.md
```

## Testing

Run the comprehensive test suite:

```bash
# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_models.py

# Run with verbose output
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=domain
```

The test suite covers:
- DFA creation and validation
- String evaluation and tracing
- String generation algorithms
- JSON save/load functionality
- Error handling and edge cases

## Technical Details

### DFA Definition

A Deterministic Finite Automaton is defined as M = (Q, Σ, δ, q₀, F) where:
- Q: Finite set of states
- Σ: Finite set of input symbols (alphabet)
- δ: Transition function Q × Σ → Q
- q₀: Start state (q₀ ∈ Q)
- F: Set of accepting states (F ⊆ Q)

### String Generation Algorithm

The application uses a Breadth-First Search (BFS) approach to generate valid strings:

1. Start from the initial state with empty string
2. Explore all possible transitions level by level
3. Maintain strings in order of increasing length
4. Within each length, order strings lexicographically
5. Collect accepting strings until reaching the desired count

### Error Handling

The application includes comprehensive error handling:
- Invalid DFA definitions (missing transitions, invalid states)
- Symbol validation (strings containing symbols not in alphabet)
- File I/O errors (permissions, invalid JSON)
- User input validation

## Dependencies

- **Python 3.11+**: Core language requirement
- **tkinter**: GUI framework (included with Python)
- **pytest**: Testing framework (optional, for running tests)
- **json**: JSON handling (built-in Python module)
- **os**: File system operations (built-in Python module)

## Contributing

This is a complete, self-contained application. The code follows PEP 8 style guidelines and includes comprehensive documentation.

## License

This project is provided as-is for educational purposes.

## Troubleshooting

### Common Issues

1. **"No module named 'domain'"**: Make sure you're running the application from the correct directory
2. **GUI doesn't appear**: Check that tkinter is installed (usually included with Python)
3. **JSON load errors**: Verify the JSON file format matches the required structure
4. **Invalid transitions**: Ensure every state has transitions defined for every symbol in the alphabet

### Getting Help

If you encounter issues:
1. Check the error messages in the GUI
2. Verify your DFA definition is complete
3. Ensure JSON files are valid
4. Run the test suite to verify the application is working correctly

## Example DFA

The included example DFA accepts strings ending in "01":

- States: {q0, q1, q2}
- Alphabet: {0, 1}
- Start: q0
- Accept: {q2}
- Transitions:
  - q0: 0→q0, 1→q1
  - q1: 0→q2, 1→q1
  - q2: 0→q0, 1→q1

This DFA accepts strings like: "01", "001", "101", "0001", "1001", "1101", etc.
