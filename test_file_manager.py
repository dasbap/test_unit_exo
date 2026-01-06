"""
Unit tests for FileManager class

These tests demonstrate how the Dependency Inversion Principle (DIP) 
makes FileManager testable by injecting mock implementations.
"""

import unittest
from typing import List
from fmgr import FileManager


# ============================================================================
# MOCK IMPLEMENTATIONS FOR TESTING
# ============================================================================

class MockFileSystemOperations:
    """Mock implementation of IFileSystemOperations for testing"""
    
    def __init__(self):
        self.copied_files: List[tuple] = []
        self.moved_files: List[tuple] = []
        self.deleted_files: List[str] = []
        self.deleted_directories: List[str] = []
        self.existing_paths: set = set()
        self.files: set = set()
        self.directories: set = set()
    
    def copy_file(self, source: str, destination: str) -> None:
        self.copied_files.append((source, destination))
    
    def move_file(self, source: str, destination: str) -> None:
        self.moved_files.append((source, destination))
    
    def delete_file(self, path: str) -> None:
        self.deleted_files.append(path)
    
    def delete_directory(self, path: str) -> None:
        self.deleted_directories.append(path)
    
    def exists(self, path: str) -> bool:
        return path in self.existing_paths
    
    def is_file(self, path: str) -> bool:
        return path in self.files
    
    def is_dir(self, path: str) -> bool:
        return path in self.directories
    
    # Helper methods for setting up test scenarios
    def add_file(self, path: str) -> None:
        self.existing_paths.add(path)
        self.files.add(path)
    
    def add_directory(self, path: str) -> None:
        self.existing_paths.add(path)
        self.directories.add(path)


class MockFileExplorer:
    """Mock implementation of IFileExplorer for testing"""
    
    def __init__(self, current_path: str = "/test/path"):
        self._current_path = current_path
        self._contents: List[str] = []
    
    def get_current_path(self) -> str:
        return self._current_path
    
    def list_directory_contents(self) -> List[str]:
        return self._contents
    
    def set_contents(self, contents: List[str]) -> None:
        self._contents = contents


class MockFileSelector:
    """Mock implementation of IFileSelector for testing"""
    
    def __init__(self):
        self._selected_files: List[str] = []
        self.selection_cleared = False
    
    def get_selected_files(self) -> List[str]:
        return self._selected_files
    
    def clear_selection(self) -> None:
        self._selected_files.clear()
        self.selection_cleared = True
    
    # Helper method for setting up test scenarios
    def set_selected_files(self, files: List[str]) -> None:
        self._selected_files = files.copy()


class MockUserInterface:
    """Mock implementation of IUserInterface for testing"""
    
    def __init__(self):
        self.messages: List[str] = []
        self.errors: List[str] = []
    
    def display_message(self, message: str) -> None:
        self.messages.append(message)
    
    def display_error(self, message: str) -> None:
        self.errors.append(message)


# ============================================================================
# TEST CASES
# ============================================================================

class TestFileManagerCopy(unittest.TestCase):
    """Tests for the copy_files method"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.mock_fs = MockFileSystemOperations()
        self.mock_explorer = MockFileExplorer()
        self.mock_selector = MockFileSelector()
        self.mock_ui = MockUserInterface()
        
        self.file_manager = FileManager(
            file_explorer=self.mock_explorer,
            file_selector=self.mock_selector,
            file_system=self.mock_fs,
            user_interface=self.mock_ui
        )
    
    def test_copy_single_file(self):
        """Test copying a single file"""
        # Arrange
        self.mock_fs.add_file("/source/file1.txt")
        self.mock_selector.set_selected_files(["/source/file1.txt"])
        
        # Act
        result = self.file_manager.copy_files("/destination")
        
        # Assert
        self.assertEqual(result, 1)
        self.assertEqual(len(self.mock_fs.copied_files), 1)
        self.assertEqual(self.mock_fs.copied_files[0], ("/source/file1.txt", "/destination"))
        self.assertTrue(self.mock_selector.selection_cleared)
        self.assertIn("1 file(s) copied", self.mock_ui.messages[0])
    
    def test_copy_multiple_files(self):
        """Test copying multiple files"""
        # Arrange
        self.mock_fs.add_file("/source/file1.txt")
        self.mock_fs.add_file("/source/file2.txt")
        self.mock_selector.set_selected_files(["/source/file1.txt", "/source/file2.txt"])
        
        # Act
        result = self.file_manager.copy_files("/destination")
        
        # Assert
        self.assertEqual(result, 2)
        self.assertEqual(len(self.mock_fs.copied_files), 2)
    
    def test_copy_non_existent_file_skipped(self):
        """Test that non-existent files are skipped"""
        # Arrange
        self.mock_selector.set_selected_files(["/source/nonexistent.txt"])
        
        # Act
        result = self.file_manager.copy_files("/destination")
        
        # Assert
        self.assertEqual(result, 0)
        self.assertEqual(len(self.mock_fs.copied_files), 0)


class TestFileManagerMove(unittest.TestCase):
    """Tests for the move_files method"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.mock_fs = MockFileSystemOperations()
        self.mock_explorer = MockFileExplorer()
        self.mock_selector = MockFileSelector()
        self.mock_ui = MockUserInterface()
        
        self.file_manager = FileManager(
            file_explorer=self.mock_explorer,
            file_selector=self.mock_selector,
            file_system=self.mock_fs,
            user_interface=self.mock_ui
        )
    
    def test_move_single_file(self):
        """Test moving a single file"""
        # Arrange
        self.mock_fs.add_file("/source/file1.txt")
        self.mock_selector.set_selected_files(["/source/file1.txt"])
        
        # Act
        result = self.file_manager.move_files("/destination")
        
        # Assert
        self.assertEqual(result, 1)
        self.assertEqual(len(self.mock_fs.moved_files), 1)
        self.assertEqual(self.mock_fs.moved_files[0], ("/source/file1.txt", "/destination"))


class TestFileManagerDelete(unittest.TestCase):
    """Tests for the delete_files method"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.mock_fs = MockFileSystemOperations()
        self.mock_explorer = MockFileExplorer()
        self.mock_selector = MockFileSelector()
        self.mock_ui = MockUserInterface()
        
        self.file_manager = FileManager(
            file_explorer=self.mock_explorer,
            file_selector=self.mock_selector,
            file_system=self.mock_fs,
            user_interface=self.mock_ui
        )
    
    def test_delete_file(self):
        """Test deleting a file"""
        # Arrange
        self.mock_fs.add_file("/path/file1.txt")
        self.mock_selector.set_selected_files(["/path/file1.txt"])
        
        # Act
        result = self.file_manager.delete_files()
        
        # Assert
        self.assertEqual(result, 1)
        self.assertIn("/path/file1.txt", self.mock_fs.deleted_files)
    
    def test_delete_directory(self):
        """Test deleting a directory"""
        # Arrange
        self.mock_fs.add_directory("/path/folder")
        self.mock_selector.set_selected_files(["/path/folder"])
        
        # Act
        result = self.file_manager.delete_files()
        
        # Assert
        self.assertEqual(result, 1)
        self.assertIn("/path/folder", self.mock_fs.deleted_directories)
    
    def test_delete_mixed_files_and_directories(self):
        """Test deleting both files and directories"""
        # Arrange
        self.mock_fs.add_file("/path/file1.txt")
        self.mock_fs.add_directory("/path/folder")
        self.mock_selector.set_selected_files(["/path/file1.txt", "/path/folder"])
        
        # Act
        result = self.file_manager.delete_files()
        
        # Assert
        self.assertEqual(result, 2)
        self.assertEqual(len(self.mock_fs.deleted_files), 1)
        self.assertEqual(len(self.mock_fs.deleted_directories), 1)


if __name__ == "__main__":
    unittest.main()
