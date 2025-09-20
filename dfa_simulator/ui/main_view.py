"""
Main GUI view for the DFA Simulator.

This module contains the main Tkinter window with tabs for different
DFA operations: define, evaluate, generate, and save/load.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import os
from typing import Optional, Dict, Set

from domain.models import DFA, DFAValidationError, SymbolNotInAlphabet
from domain.evaluator import evaluate, get_evaluation_summary
from domain.generator import generate_first_n, get_string_generation_summary
from domain.io_json import save_dfa, load_dfa, get_dfa_info
from ui.dialogs import (
    TransitionDialog, StatesDialog, AlphabetDialog, show_file_dialog
)


class DFAView:
    """Main GUI view for the DFA Simulator."""
    
    def __init__(self):
        """Initialize the main window."""
        self.dfa: Optional[DFA] = None
        self.current_file: Optional[str] = None
        
        self._create_main_window()
        self._create_menu()
        self._create_notebook()
        self._create_tabs()
        self._update_ui_state()
    
    def _create_main_window(self):
        """Create the main window."""
        self.root = tk.Tk()
        self.root.title("DFA Simulator")
        self.root.geometry("800x600")
        self.root.minsize(600, 400)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
    
    def _create_menu(self):
        """Create the menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New DFA", command=self._new_dfa)
        file_menu.add_command(label="Load DFA...", command=self._load_dfa)
        file_menu.add_command(label="Save DFA", command=self._save_dfa)
        file_menu.add_command(label="Save DFA As...", command=self._save_dfa_as)
        file_menu.add_separator()
        file_menu.add_command(label="Load Example", command=self._load_example)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._show_about)
        help_menu.add_command(label="JSON Format", command=self._show_json_format)
    
    def _create_notebook(self):
        """Create the main notebook widget."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def _create_tabs(self):
        """Create all the tabs."""
        self._create_define_tab()
        self._create_evaluate_tab()
        self._create_generate_tab()
        self._create_file_tab()
    
    def _create_define_tab(self):
        """Create the DFA definition tab."""
        self.define_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.define_frame, text="Define DFA")
        
        # Main frame with padding
        main_frame = ttk.Frame(self.define_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Define Deterministic Finite Automaton",
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 20))
        
        # DFA components frame
        components_frame = ttk.Frame(main_frame)
        components_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left column
        left_frame = ttk.Frame(components_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # States section
        states_frame = ttk.LabelFrame(left_frame, text="States", padding="10")
        states_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.states_text = tk.Text(states_frame, height=4, width=30)
        self.states_text.pack(fill=tk.X)
        
        ttk.Button(states_frame, text="Edit States", 
                  command=self._edit_states).pack(pady=(5, 0))
        
        # Alphabet section
        alphabet_frame = ttk.LabelFrame(left_frame, text="Alphabet", padding="10")
        alphabet_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.alphabet_text = tk.Text(alphabet_frame, height=3, width=30)
        self.alphabet_text.pack(fill=tk.X)
        
        ttk.Button(alphabet_frame, text="Edit Alphabet", 
                  command=self._edit_alphabet).pack(pady=(5, 0))
        
        # Right column
        right_frame = ttk.Frame(components_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Start state section
        start_frame = ttk.LabelFrame(right_frame, text="Start State", padding="10")
        start_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.start_var = tk.StringVar()
        self.start_combo = ttk.Combobox(start_frame, textvariable=self.start_var, 
                                       state="readonly", width=20)
        self.start_combo.pack(fill=tk.X)
        
        # Accept states section
        accept_frame = ttk.LabelFrame(right_frame, text="Accept States", padding="10")
        accept_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.accept_text = tk.Text(accept_frame, height=4, width=30)
        self.accept_text.pack(fill=tk.X)
        
        # Transitions section
        transitions_frame = ttk.LabelFrame(right_frame, text="Transitions", padding="10")
        transitions_frame.pack(fill=tk.BOTH, expand=True)
        
        self.transitions_text = tk.Text(transitions_frame, height=8, width=40)
        self.transitions_text.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(transitions_frame, text="Edit Transitions", 
                  command=self._edit_transitions).pack(pady=(5, 0))
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(buttons_frame, text="Create DFA", command=self._create_dfa,
                  style="Accent.TButton").pack(side=tk.LEFT)
        
        self.status_label = ttk.Label(buttons_frame, text="No DFA defined",
                                     foreground="red")
        self.status_label.pack(side=tk.RIGHT)
    
    def _create_evaluate_tab(self):
        """Create the string evaluation tab."""
        self.evaluate_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.evaluate_frame, text="Evaluate String")
        
        # Main frame with padding
        main_frame = ttk.Frame(self.evaluate_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Evaluate Input String",
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Input section
        input_frame = ttk.LabelFrame(main_frame, text="Input", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))
        
        # String input
        string_frame = ttk.Frame(input_frame)
        string_frame.pack(fill=tk.X)
        
        ttk.Label(string_frame, text="String to evaluate:").pack(side=tk.LEFT)
        self.string_entry = ttk.Entry(string_frame, font=("Courier", 12))
        self.string_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 10))
        self.string_entry.bind('<Return>', lambda e: self._evaluate_string())
        
        ttk.Button(string_frame, text="Evaluate", command=self._evaluate_string).pack(side=tk.RIGHT)
        
        # Result section
        result_frame = ttk.LabelFrame(main_frame, text="Result", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        # Result display
        self.result_text = scrolledtext.ScrolledText(result_frame, height=15, 
                                                   font=("Courier", 10))
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
        # Result status
        self.result_status = ttk.Label(result_frame, text="Enter a string to evaluate",
                                     font=("Arial", 12))
        self.result_status.pack(pady=(5, 0))
    
    def _create_generate_tab(self):
        """Create the string generation tab."""
        self.generate_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.generate_frame, text="Generate Strings")
        
        # Main frame with padding
        main_frame = ttk.Frame(self.generate_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Generate Valid Strings",
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Controls section
        controls_frame = ttk.LabelFrame(main_frame, text="Generation Settings", padding="10")
        controls_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Number of strings
        count_frame = ttk.Frame(controls_frame)
        count_frame.pack(fill=tk.X)
        
        ttk.Label(count_frame, text="Number of strings to generate:").pack(side=tk.LEFT)
        self.count_var = tk.StringVar(value="10")
        count_spinbox = ttk.Spinbox(count_frame, from_=1, to=100, textvariable=self.count_var,
                                   width=10)
        count_spinbox.pack(side=tk.LEFT, padx=(10, 0))
        
        ttk.Button(controls_frame, text="Generate", command=self._generate_strings,
                  style="Accent.TButton").pack(side=tk.RIGHT)
        
        # Results section
        results_frame = ttk.LabelFrame(main_frame, text="Generated Strings", padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Results display
        self.generated_text = scrolledtext.ScrolledText(results_frame, height=15,
                                                      font=("Courier", 10))
        self.generated_text.pack(fill=tk.BOTH, expand=True)
        
        # Generation status
        self.generation_status = ttk.Label(results_frame, text="Click Generate to create strings",
                                         font=("Arial", 12))
        self.generation_status.pack(pady=(5, 0))
    
    def _create_file_tab(self):
        """Create the file operations tab."""
        self.file_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.file_frame, text="Save/Load")
        
        # Main frame with padding
        main_frame = ttk.Frame(self.file_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Save and Load DFA",
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Current file info
        info_frame = ttk.LabelFrame(main_frame, text="Current DFA", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.file_info_text = tk.Text(info_frame, height=6, width=70)
        self.file_info_text.pack(fill=tk.X)
        
        # File operations
        operations_frame = ttk.LabelFrame(main_frame, text="File Operations", padding="10")
        operations_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Buttons
        buttons_frame = ttk.Frame(operations_frame)
        buttons_frame.pack(fill=tk.X)
        
        ttk.Button(buttons_frame, text="Load DFA", command=self._load_dfa).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Save DFA", command=self._save_dfa).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Save As...", command=self._save_dfa_as).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(buttons_frame, text="Load Example", command=self._load_example).pack(side=tk.LEFT, padx=(0, 5))
        
        # JSON format info
        format_frame = ttk.LabelFrame(main_frame, text="JSON Format", padding="10")
        format_frame.pack(fill=tk.BOTH, expand=True)
        
        format_text = """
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
        """
        
        self.format_text_widget = tk.Text(format_frame, height=12, width=70, 
                                        font=("Courier", 9))
        self.format_text_widget.pack(fill=tk.BOTH, expand=True)
        self.format_text_widget.insert(tk.END, format_text.strip())
        self.format_text_widget.config(state=tk.DISABLED)
    
    def _edit_states(self):
        """Edit DFA states."""
        current_states = set()
        current_start = ""
        current_accept = set()
        
        if self.dfa:
            current_states = self.dfa.states
            current_start = self.dfa.start
            current_accept = self.dfa.accept
        
        dialog = StatesDialog(self.root, current_states, current_start, current_accept)
        result = dialog.show()
        
        if result:
            self._update_states_display(result)
    
    def _edit_alphabet(self):
        """Edit DFA alphabet."""
        current_alphabet = set()
        if self.dfa:
            current_alphabet = self.dfa.alphabet
        
        dialog = AlphabetDialog(self.root, current_alphabet)
        result = dialog.show()
        
        if result:
            self._update_alphabet_display(result)
    
    def _edit_transitions(self):
        """Edit DFA transitions."""
        if not hasattr(self, '_current_states') or not hasattr(self, '_current_alphabet'):
            messagebox.showerror("Error", "Please define states and alphabet first.")
            return
        
        current_transitions = {}
        if self.dfa:
            current_transitions = self.dfa.delta
        
        dialog = TransitionDialog(self.root, self._current_states, 
                                 self._current_alphabet, current_transitions)
        result = dialog.show()
        
        if result:
            self._update_transitions_display(result)
    
    def _update_states_display(self, states_info):
        """Update the states display."""
        self._current_states = states_info['states']
        self._current_start = states_info['start']
        self._current_accept = states_info['accept']
        
        # Update states text
        self.states_text.delete(1.0, tk.END)
        self.states_text.insert(tk.END, ", ".join(sorted(self._current_states)))
        
        # Update start state combo
        self.start_var.set(self._current_start)
        self.start_combo['values'] = sorted(self._current_states)
        
        # Update accept states text
        self.accept_text.delete(1.0, tk.END)
        self.accept_text.insert(tk.END, ", ".join(sorted(self._current_accept)))
    
    def _update_alphabet_display(self, alphabet):
        """Update the alphabet display."""
        self._current_alphabet = alphabet
        
        # Update alphabet text
        self.alphabet_text.delete(1.0, tk.END)
        self.alphabet_text.insert(tk.END, ", ".join(sorted(self._current_alphabet)))
    
    def _update_transitions_display(self, transitions):
        """Update the transitions display."""
        self._current_transitions = transitions
        
        # Update transitions text
        self.transitions_text.delete(1.0, tk.END)
        for state in sorted(transitions.keys()):
            self.transitions_text.insert(tk.END, f"{state}:\n")
            for symbol in sorted(transitions[state].keys()):
                next_state = transitions[state][symbol]
                self.transitions_text.insert(tk.END, f"  '{symbol}' → {next_state}\n")
            self.transitions_text.insert(tk.END, "\n")
    
    def _create_dfa(self):
        """Create a new DFA from the current inputs."""
        try:
            if not hasattr(self, '_current_states') or not self._current_states:
                messagebox.showerror("Error", "Please define states first.")
                return
            
            if not hasattr(self, '_current_alphabet') or not self._current_alphabet:
                messagebox.showerror("Error", "Please define alphabet first.")
                return
            
            if not hasattr(self, '_current_transitions') or not self._current_transitions:
                messagebox.showerror("Error", "Please define transitions first.")
                return
            
            # Create DFA
            self.dfa = DFA(
                states=self._current_states,
                alphabet=self._current_alphabet,
                start=self._current_start,
                accept=self._current_accept,
                delta=self._current_transitions
            )
            
            self.status_label.config(text="DFA created successfully", foreground="green")
            self._update_ui_state()
            self._update_file_info()
            
        except DFAValidationError as e:
            messagebox.showerror("DFA Validation Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create DFA: {e}")
    
    def _evaluate_string(self):
        """Evaluate the input string."""
        if not self.dfa:
            messagebox.showerror("Error", "Please create or load a DFA first.")
            return
        
        string = self.string_entry.get().strip()
        if not string:
            messagebox.showerror("Error", "Please enter a string to evaluate.")
            return
        
        try:
            accepted, trace = evaluate(self.dfa, string)
            
            # Display detailed result
            summary = get_evaluation_summary(self.dfa, string)
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, summary)
            
            # Update status
            if accepted:
                self.result_status.config(text="✓ ACCEPTED", foreground="green")
            else:
                self.result_status.config(text="✗ REJECTED", foreground="red")
                
        except SymbolNotInAlphabet as e:
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"ERROR: {e}")
            self.result_status.config(text="ERROR", foreground="red")
        except Exception as e:
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, f"ERROR: {e}")
            self.result_status.config(text="ERROR", foreground="red")
    
    def _generate_strings(self):
        """Generate valid strings."""
        if not self.dfa:
            messagebox.showerror("Error", "Please create or load a DFA first.")
            return
        
        try:
            count = int(self.count_var.get())
            if count <= 0:
                messagebox.showerror("Error", "Count must be positive.")
                return
            
            strings = generate_first_n(self.dfa, count)
            
            # Display results
            summary = get_string_generation_summary(self.dfa, count)
            self.generated_text.delete(1.0, tk.END)
            self.generated_text.insert(tk.END, summary)
            
            # Update status
            if strings:
                self.generation_status.config(text=f"Generated {len(strings)} strings", 
                                            foreground="green")
            else:
                self.generation_status.config(text="No valid strings found", 
                                            foreground="orange")
                
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number.")
        except Exception as e:
            self.generated_text.delete(1.0, tk.END)
            self.generated_text.insert(tk.END, f"ERROR: {e}")
            self.generation_status.config(text="ERROR", foreground="red")
    
    def _new_dfa(self):
        """Create a new DFA."""
        if messagebox.askyesno("New DFA", "Create a new DFA? Current work will be lost."):
            self.dfa = None
            self.current_file = None
            self._clear_all_inputs()
            self._update_ui_state()
            self._update_file_info()
    
    def _load_dfa(self):
        """Load a DFA from file."""
        file_path = show_file_dialog(
            self.root, "Load DFA", [("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                self.dfa = load_dfa(file_path)
                self.current_file = file_path
                self._populate_from_dfa()
                self._update_ui_state()
                self._update_file_info()
                messagebox.showinfo("Success", f"DFA loaded from {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load DFA: {e}")
    
    def _save_dfa(self):
        """Save the current DFA."""
        if not self.dfa:
            messagebox.showerror("Error", "No DFA to save.")
            return
        
        if self.current_file:
            try:
                save_dfa(self.dfa, self.current_file)
                messagebox.showinfo("Success", f"DFA saved to {self.current_file}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save DFA: {e}")
        else:
            self._save_dfa_as()
    
    def _save_dfa_as(self):
        """Save the current DFA with a new name."""
        if not self.dfa:
            messagebox.showerror("Error", "No DFA to save.")
            return
        
        file_path = show_file_dialog(
            self.root, "Save DFA As", [("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                save_dfa(self.dfa, file_path)
                self.current_file = file_path
                messagebox.showinfo("Success", f"DFA saved to {file_path}")
                self._update_file_info()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save DFA: {e}")
    
    def _load_example(self):
        """Load the example DFA."""
        example_path = os.path.join(os.path.dirname(__file__), "..", "examples", "dfa_ends_with_01.json")
        if os.path.exists(example_path):
            try:
                self.dfa = load_dfa(example_path)
                self.current_file = example_path
                self._populate_from_dfa()
                self._update_ui_state()
                self._update_file_info()
                messagebox.showinfo("Success", "Example DFA loaded (accepts strings ending in '01')")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load example: {e}")
        else:
            messagebox.showerror("Error", "Example file not found.")
    
    def _populate_from_dfa(self):
        """Populate the UI with data from the current DFA."""
        if not self.dfa:
            return
        
        self._current_states = self.dfa.states
        self._current_alphabet = self.dfa.alphabet
        self._current_start = self.dfa.start
        self._current_accept = self.dfa.accept
        self._current_transitions = self.dfa.delta
        
        self._update_states_display({
            'states': self._current_states,
            'start': self._current_start,
            'accept': self._current_accept
        })
        self._update_alphabet_display(self._current_alphabet)
        self._update_transitions_display(self._current_transitions)
    
    def _clear_all_inputs(self):
        """Clear all input fields."""
        self.states_text.delete(1.0, tk.END)
        self.alphabet_text.delete(1.0, tk.END)
        self.start_var.set("")
        self.accept_text.delete(1.0, tk.END)
        self.transitions_text.delete(1.0, tk.END)
        self.string_entry.delete(0, tk.END)
        self.result_text.delete(1.0, tk.END)
        self.generated_text.delete(1.0, tk.END)
        
        # Clear internal state
        if hasattr(self, '_current_states'):
            delattr(self, '_current_states')
        if hasattr(self, '_current_alphabet'):
            delattr(self, '_current_alphabet')
        if hasattr(self, '_current_transitions'):
            delattr(self, '_current_transitions')
    
    def _update_ui_state(self):
        """Update the UI state based on whether a DFA is loaded."""
        has_dfa = self.dfa is not None
        
        # Enable/disable evaluate and generate functionality
        self.string_entry.config(state=tk.NORMAL if has_dfa else tk.DISABLED)
        self.count_var.set("10" if has_dfa else "0")
        
        if not has_dfa:
            self.result_status.config(text="No DFA loaded", foreground="gray")
            self.generation_status.config(text="No DFA loaded", foreground="gray")
    
    def _update_file_info(self):
        """Update the file information display."""
        self.file_info_text.delete(1.0, tk.END)
        
        if self.dfa:
            info = f"DFA Information:\n"
            info += f"States: {len(self.dfa.states)} ({', '.join(sorted(self.dfa.states))})\n"
            info += f"Alphabet: {len(self.dfa.alphabet)} ({', '.join(sorted(self.dfa.alphabet))})\n"
            info += f"Start State: {self.dfa.start}\n"
            info += f"Accept States: {len(self.dfa.accept)} ({', '.join(sorted(self.dfa.accept))})\n"
            info += f"Transitions: {sum(len(transitions) for transitions in self.dfa.delta.values())}\n"
            if self.current_file:
                info += f"File: {self.current_file}"
            else:
                info += "File: Not saved"
        else:
            info = "No DFA loaded"
        
        self.file_info_text.insert(tk.END, info)
    
    def _show_about(self):
        """Show the about dialog."""
        about_text = """DFA Simulator
        
Version: 1.0
Created with Python and Tkinter

This application allows you to:
• Define Deterministic Finite Automata
• Evaluate input strings with step-by-step traces
• Generate valid strings of the language
• Save and load DFA definitions in JSON format

Features:
• Interactive GUI for DFA definition
• Detailed evaluation traces
• BFS-based string generation
• JSON persistence
• Example DFA included
        """
        messagebox.showinfo("About DFA Simulator", about_text.strip())
    
    def _show_json_format(self):
        """Show JSON format information."""
        from ..domain.io_json import get_json_format_description
        messagebox.showinfo("JSON Format", get_json_format_description().strip())
    
    def run(self):
        """Run the main GUI loop."""
        self.root.mainloop()
