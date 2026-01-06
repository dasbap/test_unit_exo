import os
import shutil
from abc import ABC, abstractmethod
from typing import List, Protocol

""" File Manager Console Application 
    Generated with Claude 3.5 Haiku
    With 2 prompts : 
        Génère un programme console python qui permet d'explorer les fichiers, 
        en sélectionner pour copier, déplacer et supprimer les fichiers sélectionnés. 
        Une classe "métier" regroupe les fonctions de sélection, copie, déplacement 
        et suppression.

        Deux rectifications : il faudrait passer le code et l'interface en anglais 
        et sortir la sélection de la classe "métier"
    
    Refactored to follow SOLID principles:
        - SRP: FileExplorer handles exploration, FileManager handles file operations
        - OCP: Classes are open for extension via interfaces
        - LSP: Implementations can be substituted
        - ISP: Small, focused interfaces
        - DIP: High-level modules depend on abstractions
"""


# ============================================================================
# INTERFACES (Abstractions) - Following ISP (Interface Segregation Principle)
# ============================================================================

class IFileSystemOperations(Protocol):
    """Interface for file system operations (abstraction of os/shutil modules)
    Following ISP: Only file operation methods needed by FileManager
    """
    
    def copy_file(self, source: str, destination: str) -> None:
        """Copy a file from source to destination"""
        ...
    
    def move_file(self, source: str, destination: str) -> None:
        """Move a file from source to destination"""
        ...
    
    def delete_file(self, path: str) -> None:
        """Delete a file"""
        ...
    
    def delete_directory(self, path: str) -> None:
        """Delete a directory and its contents"""
        ...
    
    def exists(self, path: str) -> bool:
        """Check if a path exists"""
        ...
    
    def is_file(self, path: str) -> bool:
        """Check if path is a file"""
        ...
    
    def is_dir(self, path: str) -> bool:
        """Check if path is a directory"""
        ...


class IFileExplorer(Protocol):
    """Interface for file exploration operations
    Following ISP: Only exploration methods
    """
    
    def get_current_path(self) -> str:
        """Return the current directory path"""
        ...
    
    def list_directory_contents(self) -> List[str]:
        """List contents of the current directory"""
        ...


class IFileSelector(Protocol):
    """Interface for file selection operations
    Following ISP: Only selection methods needed by FileManager
    """
    
    def get_selected_files(self) -> List[str]:
        """Return the list of currently selected files"""
        ...
    
    def clear_selection(self) -> None:
        """Clear the current file selection"""
        ...


class IUserInterface(Protocol):
    """Interface for user interface operations
    Following ISP: Only UI methods for displaying messages
    """
    
    def display_message(self, message: str) -> None:
        """Display a message to the user"""
        ...
    
    def display_error(self, message: str) -> None:
        """Display an error message to the user"""
        ...


# ============================================================================
# IMPLEMENTATIONS
# ============================================================================

class RealFileSystemOperations:
    """Concrete implementation using os and shutil modules"""
    
    def copy_file(self, source: str, destination: str) -> None:
        shutil.copy2(source, destination)
    
    def move_file(self, source: str, destination: str) -> None:
        shutil.move(source, destination)
    
    def delete_file(self, path: str) -> None:
        os.remove(path)
    
    def delete_directory(self, path: str) -> None:
        shutil.rmtree(path)
    
    def exists(self, path: str) -> bool:
        return os.path.exists(path)
    
    def is_file(self, path: str) -> bool:
        return os.path.isfile(path)
    
    def is_dir(self, path: str) -> bool:
        return os.path.isdir(path)


class ConsoleUserInterface:
    """Concrete implementation for console output"""
    
    def display_message(self, message: str) -> None:
        print(message)
    
    def display_error(self, message: str) -> None:
        print(f"Error: {message}")


class FileSelector:
    def __init__(self):
        self.selected_files = []
        self.current_directory_contents = []

    def set_directory_contents(self, contents):
        """Set the current directory contents"""
        self.current_directory_contents = contents

    def select_files_by_indices(self, indices, directory_path):
        """Select files based on indices"""
        try:
            # Convert input string to list of indices
            selected_indices = [int(i.strip()) for i in indices.split(',')]
            
            # Reset previous selection
            self.selected_files.clear()
            
            # Select files
            for index in selected_indices:
                if 0 <= index < len(self.current_directory_contents):
                    full_path = os.path.join(directory_path, self.current_directory_contents[index])
                    self.selected_files.append(full_path)
            
            print("Selected files:")
            for file in self.selected_files:
                print(f" - {os.path.basename(file)}")
            
            return self.selected_files
        except ValueError:
            print("Invalid input. Please enter valid indices.")
            return []
        except Exception as e:
            print(f"Error selecting files: {e}")
            return []

    def get_selected_files(self):
        """Return the list of currently selected files"""
        return self.selected_files

    def clear_selection(self):
        """Clear the current file selection"""
        self.selected_files.clear()


class FileExplorer:
    """Class responsible for file system exploration (SRP - Single Responsibility Principle)"""
    
    def __init__(self):
        self.current_path = os.path.expanduser('~')

    def get_current_path(self):
        """Return the current directory path"""
        return self.current_path

    def set_current_path(self, path):
        """Set the current directory path"""
        self.current_path = path

    def list_directory_contents(self):
        """List contents of the current directory"""
        try:
            return os.listdir(self.current_path)
        except Exception as e:
            print(f"Error loading directory contents: {e}")
            return []

    def display_directory_contents(self):
        """Display contents of the current directory"""
        try:
            contents = self.list_directory_contents()
            print(f"\nCurrent Directory: {self.current_path}")
            print("-" * 50)
            for index, element in enumerate(contents):
                full_path = os.path.join(self.current_path, element)
                element_type = "📁 Folder" if os.path.isdir(full_path) else "📄 File"
                print(f"{index}. {element_type}: {element}")
            return contents
        except PermissionError:
            print("Access denied to this directory.")
            return []
        except Exception as e:
            print(f"Error: {e}")
            return []

    def navigate(self, index):
        """Navigate to a subdirectory"""
        try:
            contents = os.listdir(self.current_path)
            selected_element = contents[index]
            full_path = os.path.join(self.current_path, selected_element)
            
            if os.path.isdir(full_path):
                self.current_path = full_path
                self.display_directory_contents()
            else:
                print(f"Cannot open file {selected_element}")
        except Exception as e:
            print(f"Navigation error: {e}")

    def go_to_parent_directory(self):
        """Move to the parent directory"""
        self.current_path = os.path.dirname(self.current_path)
        self.display_directory_contents()


class FileManager:
    """Class responsible for file operations: copy, move, delete
    
    Following DIP (Dependency Inversion Principle):
    - Depends on abstractions (interfaces) not concrete implementations
    - Dependencies are injected via constructor
    
    This makes the class testable by allowing mock implementations to be injected.
    """
    
    def __init__(
        self,
        file_explorer: IFileExplorer,
        file_selector: IFileSelector,
        file_system: IFileSystemOperations,
        user_interface: IUserInterface
    ):
        """Constructor with dependency injection
        
        Args:
            file_explorer: Implementation of IFileExplorer for directory exploration
            file_selector: Implementation of IFileSelector for file selection
            file_system: Implementation of IFileSystemOperations for file operations
            user_interface: Implementation of IUserInterface for user feedback
        """
        self._file_explorer = file_explorer
        self._file_selector = file_selector
        self._file_system = file_system
        self._ui = user_interface

    def get_current_path(self) -> str:
        """Return the current directory path"""
        return self._file_explorer.get_current_path()

    def copy_files(self, destination: str) -> int:
        """Copy selected files to destination
        
        Args:
            destination: Path to copy files to
            
        Returns:
            Number of files copied
        """
        try:
            selected_files = self._file_selector.get_selected_files()
            copied_count = 0
            for file in selected_files:
                if self._file_system.exists(file):
                    self._file_system.copy_file(file, destination)
                    copied_count += 1
            self._ui.display_message(f"{copied_count} file(s) copied")
            self._file_selector.clear_selection()
            return copied_count
        except Exception as e:
            self._ui.display_error(f"Copy error: {e}")
            return 0

    def move_files(self, destination: str) -> int:
        """Move selected files to destination
        
        Args:
            destination: Path to move files to
            
        Returns:
            Number of files moved
        """
        try:
            selected_files = self._file_selector.get_selected_files()
            moved_count = 0
            for file in selected_files:
                if self._file_system.exists(file):
                    self._file_system.move_file(file, destination)
                    moved_count += 1
            self._ui.display_message(f"{moved_count} file(s) moved")
            self._file_selector.clear_selection()
            return moved_count
        except Exception as e:
            self._ui.display_error(f"Move error: {e}")
            return 0

    def delete_files(self) -> int:
        """Delete selected files
        
        Returns:
            Number of files/folders deleted
        """
        try:
            selected_files = self._file_selector.get_selected_files()
            deleted_count = 0
            for file in selected_files:
                if self._file_system.is_file(file):
                    self._file_system.delete_file(file)
                    deleted_count += 1
                elif self._file_system.is_dir(file):
                    self._file_system.delete_directory(file)
                    deleted_count += 1
            self._ui.display_message(f"{deleted_count} file(s)/folder(s) deleted")
            self._file_selector.clear_selection()
            return deleted_count
        except Exception as e:
            self._ui.display_error(f"Delete error: {e}")
            return 0


def main_menu():
    # Create concrete implementations
    file_system = RealFileSystemOperations()
    user_interface = ConsoleUserInterface()
    file_explorer = FileExplorer()
    file_selector = FileSelector()
    
    # Inject dependencies into FileManager (DIP - Dependency Inversion Principle)
    file_manager = FileManager(
        file_explorer=file_explorer,
        file_selector=file_selector,
        file_system=file_system,
        user_interface=user_interface
    )
    
    while True:
        print("\n--- File Explorer ---")
        print("1. Display Directory")
        print("2. Navigate")
        print("3. Go to Parent Directory")
        print("4. Select Files")
        print("5. Copy")
        print("6. Move")
        print("7. Delete")
        print("8. Quit")
        
        choice = input("Your choice: ")
        
        try:
            if choice == '1':
                contents = file_explorer.display_directory_contents()
                file_selector.set_directory_contents(contents)
            
            elif choice == '2':
                index = int(input("Enter navigation index: "))
                file_explorer.navigate(index)
            
            elif choice == '3':
                file_explorer.go_to_parent_directory()
            
            elif choice == '4':
                contents = file_explorer.display_directory_contents()
                file_selector.set_directory_contents(contents)
                indices = input("Enter file indices to select (comma-separated): ")
                file_selector.select_files_by_indices(indices, file_explorer.get_current_path())
            
            elif choice == '5':
                dest = input("Enter destination path for copying: ")
                file_manager.copy_files(dest)
            
            elif choice == '6':
                dest = input("Enter destination path for moving: ")
                file_manager.move_files(dest)
            
            elif choice == '7':
                file_manager.delete_files()
            
            elif choice == '8':
                print("Goodbye!")
                break
            
            else:
                print("Invalid choice")
        
        except Exception as e:
            print(f"An error occurred: {e}")

if __name__ == "__main__":
    main_menu()