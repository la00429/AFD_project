"""
Helper dialogs for the DFA Simulator GUI.

This module contains dialog windows for editing DFA components
like transitions, states, and file operations.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Dict, List, Optional, Tuple, Set
from domain.models import DFA, DFAValidationError


class TransitionDialog:
    """Dialog for editing DFA transitions."""
    
    def __init__(self, parent, states: Set[str], alphabet: Set[str], 
                 current_transitions: Dict[str, Dict[str, str]] = None):
        """
        Initialize the transition dialog.
        
        Args:
            parent: Parent window
            states: Set of states
            alphabet: Set of alphabet symbols
            current_transitions: Current transition function
        """
        self.parent = parent
        self.states = sorted(list(states))
        self.alphabet = sorted(list(alphabet))
        self.result = None
        
        # Initialize with current transitions or empty
        if current_transitions:
            self.transitions = {state: transitions.copy() 
                              for state, transitions in current_transitions.items()}
        else:
            self.transitions = {}
        
        self._create_dialog()
    
    def _create_dialog(self):
        """Create the transition dialog window."""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Edit Transitions")
        self.dialog.geometry("600x400")
        self.dialog.resizable(True, True)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (400 // 2)
        self.dialog.geometry(f"600x400+{x}+{y}")
        
        # Create main frame
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Instructions
        ttk.Label(main_frame, text="Edit transitions for each state and symbol:",
                 font=("Arial", 10, "bold")).pack(pady=(0, 10))
        
        # Create scrollable frame for transitions
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Store transition widgets
        self.transition_widgets = {}
        
        # Create transition inputs
        for i, state in enumerate(self.states):
            state_frame = ttk.LabelFrame(scrollable_frame, text=f"State: {state}", padding="5")
            state_frame.pack(fill=tk.X, pady=2)
            
            self.transition_widgets[state] = {}
            
            for j, symbol in enumerate(self.alphabet):
                symbol_frame = ttk.Frame(state_frame)
                symbol_frame.pack(fill=tk.X, pady=1)
                
                ttk.Label(symbol_frame, text=f"'{symbol}' →", width=8).pack(side=tk.LEFT)
                
                # ComboBox for next state
                next_state_var = tk.StringVar()
                next_state_var.set(self.transitions.get(state, {}).get(symbol, self.states[0]))
                
                combo = ttk.Combobox(symbol_frame, textvariable=next_state_var, 
                                   values=self.states, state="readonly", width=10)
                combo.pack(side=tk.LEFT, padx=(5, 0))
                
                self.transition_widgets[state][symbol] = next_state_var
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="OK", command=self._ok_clicked).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", command=self._cancel_clicked).pack(side=tk.RIGHT)
        
        # Focus on first input
        self.dialog.focus_set()
    
    def _ok_clicked(self):
        """Handle OK button click."""
        try:
            # Collect transitions
            transitions = {}
            for state in self.states:
                transitions[state] = {}
                for symbol in self.alphabet:
                    next_state = self.transition_widgets[state][symbol].get()
                    transitions[state][symbol] = next_state
            
            self.result = transitions
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"Invalid transitions: {e}")
    
    def _cancel_clicked(self):
        """Handle Cancel button click."""
        self.dialog.destroy()
    
    def show(self) -> Optional[Dict[str, Dict[str, str]]]:
        """
        Show the dialog and return the result.
        
        Returns:
            Transition dictionary or None if cancelled
        """
        self.dialog.wait_window()
        return self.result


class StatesDialog:
    """Dialog for editing DFA states."""
    
    def __init__(self, parent, current_states: Set[str] = None, 
                 current_start: str = "", current_accept: Set[str] = None):
        """
        Initialize the states dialog.
        
        Args:
            parent: Parent window
            current_states: Current set of states
            current_start: Current start state
            current_accept: Current set of accept states
        """
        self.parent = parent
        self.result = None
        
        self.states = list(current_states) if current_states else []
        self.start_state = current_start
        self.accept_states = set(current_accept) if current_accept else set()
        
        self._create_dialog()
    
    def _create_dialog(self):
        """Create the states dialog window."""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Edit States")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (300 // 2)
        self.dialog.geometry(f"400x300+{x}+{y}")
        
        # Create main frame
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # States list
        ttk.Label(main_frame, text="States:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        states_frame = ttk.Frame(main_frame)
        states_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        
        # Listbox with scrollbar
        listbox_frame = ttk.Frame(states_frame)
        listbox_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.states_listbox = tk.Listbox(listbox_frame)
        self.states_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        states_scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical")
        states_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.states_listbox.config(yscrollcommand=states_scrollbar.set)
        states_scrollbar.config(command=self.states_listbox.yview)
        
        # Add/Remove buttons
        button_frame = ttk.Frame(states_frame)
        button_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        ttk.Button(button_frame, text="Add", command=self._add_state).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Remove", command=self._remove_state).pack(fill=tk.X, pady=2)
        
        # State entry
        entry_frame = ttk.Frame(main_frame)
        entry_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.state_entry = ttk.Entry(entry_frame)
        self.state_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.state_entry.bind('<Return>', lambda e: self._add_state())
        
        # Start state selection
        ttk.Label(main_frame, text="Start State:", font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(10, 0))
        self.start_var = tk.StringVar(value=self.start_state)
        self.start_combo = ttk.Combobox(main_frame, textvariable=self.start_var, state="readonly")
        self.start_combo.pack(fill=tk.X, pady=(5, 10))
        
        # Accept states
        ttk.Label(main_frame, text="Accept States:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        
        accept_frame = ttk.Frame(main_frame)
        accept_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        
        self.accept_listbox = tk.Listbox(accept_frame, selectmode=tk.MULTIPLE)
        self.accept_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="OK", command=self._ok_clicked).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", command=self._cancel_clicked).pack(side=tk.RIGHT)
        
        # Initialize lists
        self._update_lists()
        
        # Focus on entry
        self.state_entry.focus_set()
    
    def _add_state(self):
        """Add a new state."""
        state = self.state_entry.get().strip()
        if state and state not in self.states:
            self.states.append(state)
            self.state_entry.delete(0, tk.END)
            self._update_lists()
    
    def _remove_state(self):
        """Remove selected state."""
        selection = self.states_listbox.curselection()
        if selection:
            index = selection[0]
            state = self.states[index]
            self.states.remove(state)
            if state == self.start_var.get():
                self.start_var.set("")
            if state in self.accept_states:
                self.accept_states.remove(state)
            self._update_lists()
    
    def _update_lists(self):
        """Update the state lists."""
        # Update states listbox
        self.states_listbox.delete(0, tk.END)
        for state in self.states:
            self.states_listbox.insert(tk.END, state)
        
        # Update start state combo
        self.start_combo['values'] = self.states
        if self.start_var.get() not in self.states:
            self.start_var.set("")
        
        # Update accept states listbox
        self.accept_listbox.delete(0, tk.END)
        for state in self.states:
            self.accept_listbox.insert(tk.END, state)
            if state in self.accept_states:
                self.accept_listbox.selection_set(tk.END)
    
    def _ok_clicked(self):
        """Handle OK button click."""
        if not self.states:
            messagebox.showerror("Error", "At least one state is required.")
            return
        
        start_state = self.start_var.get()
        if not start_state:
            messagebox.showerror("Error", "Start state must be selected.")
            return
        
        if start_state not in self.states:
            messagebox.showerror("Error", "Start state must be in the states list.")
            return
        
        # Get accept states
        accept_indices = self.accept_listbox.curselection()
        accept_states = {self.states[i] for i in accept_indices}
        
        self.result = {
            'states': set(self.states),
            'start': start_state,
            'accept': accept_states
        }
        self.dialog.destroy()
    
    def _cancel_clicked(self):
        """Handle Cancel button click."""
        self.dialog.destroy()
    
    def show(self) -> Optional[Dict]:
        """
        Show the dialog and return the result.
        
        Returns:
            Dictionary with states info or None if cancelled
        """
        self.dialog.wait_window()
        return self.result


class AlphabetDialog:
    """Dialog for editing DFA alphabet."""
    
    def __init__(self, parent, current_alphabet: Set[str] = None):
        """
        Initialize the alphabet dialog.
        
        Args:
            parent: Parent window
            current_alphabet: Current alphabet set
        """
        self.parent = parent
        self.result = None
        self.alphabet = list(current_alphabet) if current_alphabet else []
        
        self._create_dialog()
    
    def _create_dialog(self):
        """Create the alphabet dialog window."""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Edit Alphabet")
        self.dialog.geometry("300x250")
        self.dialog.resizable(False, False)
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (300 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (250 // 2)
        self.dialog.geometry(f"300x250+{x}+{y}")
        
        # Create main frame
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Instructions
        ttk.Label(main_frame, text="Edit alphabet symbols:", 
                 font=("Arial", 10, "bold")).pack(pady=(0, 10))
        
        # Alphabet list
        listbox_frame = ttk.Frame(main_frame)
        listbox_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.alphabet_listbox = tk.Listbox(listbox_frame)
        self.alphabet_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical")
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.alphabet_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.alphabet_listbox.yview)
        
        # Add/Remove buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(side=tk.RIGHT, padx=(10, 0))
        
        ttk.Button(button_frame, text="Add", command=self._add_symbol).pack(fill=tk.X, pady=2)
        ttk.Button(button_frame, text="Remove", command=self._remove_symbol).pack(fill=tk.X, pady=2)
        
        # Symbol entry
        entry_frame = ttk.Frame(main_frame)
        entry_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.symbol_entry = ttk.Entry(entry_frame)
        self.symbol_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.symbol_entry.bind('<Return>', lambda e: self._add_symbol())
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="OK", command=self._ok_clicked).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(button_frame, text="Cancel", command=self._cancel_clicked).pack(side=tk.RIGHT)
        
        # Initialize list
        self._update_list()
        
        # Focus on entry
        self.symbol_entry.focus_set()
    
    def _add_symbol(self):
        """Add a new symbol."""
        symbol = self.symbol_entry.get().strip()
        if symbol and symbol not in self.alphabet:
            self.alphabet.append(symbol)
            self.symbol_entry.delete(0, tk.END)
            self._update_list()
    
    def _remove_symbol(self):
        """Remove selected symbol."""
        selection = self.alphabet_listbox.curselection()
        if selection:
            index = selection[0]
            self.alphabet.pop(index)
            self._update_list()
    
    def _update_list(self):
        """Update the alphabet listbox."""
        self.alphabet_listbox.delete(0, tk.END)
        for symbol in sorted(self.alphabet):
            self.alphabet_listbox.insert(tk.END, symbol)
    
    def _ok_clicked(self):
        """Handle OK button click."""
        if not self.alphabet:
            messagebox.showerror("Error", "At least one symbol is required.")
            return
        
        self.result = set(self.alphabet)
        self.dialog.destroy()
    
    def _cancel_clicked(self):
        """Handle Cancel button click."""
        self.dialog.destroy()
    
    def show(self) -> Optional[Set[str]]:
        """
        Show the dialog and return the result.
        
        Returns:
            Alphabet set or None if cancelled
        """
        self.dialog.wait_window()
        return self.result


def show_file_dialog(parent, title: str, filetypes: List[Tuple[str, str]], 
                    initialdir: str = None) -> Optional[str]:
    """
    Show a file dialog for opening or saving files.
    
    Args:
        parent: Parent window
        title: Dialog title
        filetypes: List of (description, pattern) tuples
        initialdir: Initial directory
        
    Returns:
        Selected file path or None if cancelled
    """
    if "save" in title.lower():
        return filedialog.asksaveasfilename(
            parent=parent,
            title=title,
            filetypes=filetypes,
            defaultextension=".json",
            initialdir=initialdir
        )
    else:
        return filedialog.askopenfilename(
            parent=parent,
            title=title,
            filetypes=filetypes,
            initialdir=initialdir
        )
