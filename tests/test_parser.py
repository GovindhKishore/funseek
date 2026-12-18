
from funseek.parsing.parser import CodebaseParser


def test_parse_file_single_function(tmp_path):
    # Arrange
    filepath = tmp_path / "sample.py"
    filepath.write_text(
        "def greet():\n    return 'Hello'\n",
        encoding="utf-8",
    )
    parser = CodebaseParser()

    # Act
    result = parser.parse_file(filepath)

    # Assert
    assert len(result) == 1
    assert result[0].name == "greet"
    assert result[0].params == []
    assert result[0].class_name is None
    assert result[0].return_type is None


def test_parse_file_function_metadata(tmp_path):
    # Arrange
    filepath = tmp_path / "calculator.py"
    filepath.write_text(
        "def calculate_total(price: float, quantity: int) -> float:\n"
        '    """Calculate the total purchase cost."""\n'
        "    return price * quantity\n",
        encoding="utf-8",
    )
    parser = CodebaseParser()

    # Act
    result = parser.parse_file(filepath)

    # Assert
    assert len(result) == 1
    assert result[0].name == "calculate_total"
    assert result[0].params == ["price float", "quantity int"]
    assert result[0].return_type == "float"
    assert result[0].doc_string == "Calculate the total purchase cost."


def test_parse_file_invalid_syntax(tmp_path):
    # Arrange
    filepath = tmp_path / "broken.py"
    filepath.write_text(
        'def greet()\n    return "Hello"\n',
        encoding="utf-8",
    )
    parser = CodebaseParser()

    # Act
    result = parser.parse_file(filepath)

    # Assert
    assert result == []
    assert str(filepath) in parser.skipped_files


def test_parse_file_empty_file(tmp_path):
    # Arrange
    filepath = tmp_path / "empty.py"
    filepath.write_text("", encoding="utf-8")
    parser = CodebaseParser()

    # Act
    result = parser.parse_file(filepath)

    # Assert
    assert result == []
    assert parser.skipped_files == []


def test_parse_file_missing_file(tmp_path):
    # Arrange
    filepath = tmp_path / "missing.py"
    parser = CodebaseParser()

    # Act
    result = parser.parse_file(filepath)

    # Assert
    assert result == []
    assert str(filepath) in parser.skipped_files
