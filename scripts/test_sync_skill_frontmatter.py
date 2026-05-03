import pytest

# We need to import assert_safe from sync-skill-frontmatter.py.
# Because the file name contains dashes, we use importlib to load it.
import importlib.util
import sys
from pathlib import Path

# Path to the module
module_path = Path(__file__).parent / "sync-skill-frontmatter.py"
spec = importlib.util.spec_from_file_location("sync_skill_frontmatter", module_path)
sync_skill_frontmatter = importlib.util.module_from_spec(spec)
sys.modules["sync_skill_frontmatter"] = sync_skill_frontmatter
spec.loader.exec_module(sync_skill_frontmatter)

assert_safe = sync_skill_frontmatter.assert_safe

def test_assert_safe_happy_path():
    """Test valid inputs with no forbidden characters."""
    assert_safe("field_name", "valid value")
    assert_safe("field_name", "12345")
    assert_safe("field_name", "this_is_valid")
    assert_safe("field_name", "percentage%in%middle")

def test_assert_safe_empty_inputs():
    """Test empty strings and None values."""
    assert_safe("field_name", "")
    assert_safe("field_name", None)

def test_assert_safe_forbidden_chars_anywhere():
    """Test inputs containing characters forbidden anywhere (:, \", ', `)."""
    with pytest.raises(ValueError, match="has unsafe chars"):
        assert_safe("field_name", "value:with:colon")

    with pytest.raises(ValueError, match="has unsafe chars"):
        assert_safe("field_name", 'value"with"double"quotes')

    with pytest.raises(ValueError, match="has unsafe chars"):
        assert_safe("field_name", "value'with'single'quotes")

    with pytest.raises(ValueError, match="has unsafe chars"):
        assert_safe("field_name", "value`with`backticks")

def test_assert_safe_forbidden_start_chars():
    """Test inputs starting with characters forbidden at the beginning."""
    forbidden_starts = ["-", "?", "#", "&", "*", "!", "@", "%", ">", "|"]

    for start_char in forbidden_starts:
        with pytest.raises(ValueError, match="starts with reserved YAML char"):
            assert_safe("field_name", f"{start_char}value")

    # These characters should be fine if not at the start
    for char in forbidden_starts:
        if char == '%':
            assert_safe("field_name", f"value{char}middle")
        elif char in ['#', '&', '*', '!', '@', '`']:
            # '#' is allowed but might be tricky with spaces, so let's stick to alphanumeric before it
            assert_safe("field_name", f"value{char}middle")

def test_assert_safe_trailing_space():
    """Test inputs ending with a space."""
    with pytest.raises(ValueError, match="has trailing space"):
        assert_safe("field_name", "value with space ")

    # Starting or middle spaces are fine
    assert_safe("field_name", " value with space")
    assert_safe("field_name", "value with  space")
