"""Tests for the CodeSandbox class."""

import unittest

from apps.code_executor.executor import CodeSandbox, _indent


class TestCodeSandboxExecution(unittest.TestCase):
    """4.1.1 – Process isolation: code runs in a subprocess."""

    def setUp(self):
        self.sandbox = CodeSandbox()

    def test_simple_print(self):
        result = self.sandbox.execute('print("hello")')
        self.assertTrue(result['success'])
        self.assertIn('hello', result['output'])
        self.assertEqual(result['error'], '')

    def test_execution_time_is_positive(self):
        result = self.sandbox.execute('x = 1 + 1')
        self.assertTrue(result['success'])
        self.assertGreater(result['execution_time'], 0)

    def test_runtime_error_returns_failure(self):
        result = self.sandbox.execute('1 / 0')
        self.assertFalse(result['success'])
        self.assertIn('ZeroDivisionError', result['error'])

    def test_setup_code_runs_before_user_code(self):
        result = self.sandbox.execute(
            'print(greeting)',
            setup_code='greeting = "hi from setup"',
        )
        self.assertTrue(result['success'])
        self.assertIn('hi from setup', result['output'])

    def test_result_keys(self):
        result = self.sandbox.execute('pass')
        self.assertSetEqual(
            set(result.keys()),
            {'success', 'output', 'error', 'execution_time'},
        )


class TestCodeValidation(unittest.TestCase):
    """4.1.2 – Security validation via AST analysis."""

    def setUp(self):
        self.sandbox = CodeSandbox()

    # --- forbidden imports ---

    def test_import_os_blocked(self):
        result = self.sandbox.execute('import os')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_from_os_import_blocked(self):
        result = self.sandbox.execute('from os import path')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_import_subprocess_blocked(self):
        result = self.sandbox.execute('import subprocess')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_import_socket_blocked(self):
        result = self.sandbox.execute('import socket')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_import_sys_blocked(self):
        result = self.sandbox.execute('import sys')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_import_shutil_blocked(self):
        result = self.sandbox.execute('import shutil')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_safe_import_allowed(self):
        result = self.sandbox.execute('import math\nprint(math.pi)')
        self.assertTrue(result['success'])
        self.assertIn('3.14', result['output'])

    # --- dangerous builtins ---

    def test_eval_blocked(self):
        result = self.sandbox.execute('eval("1+1")')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_exec_blocked(self):
        result = self.sandbox.execute('exec("x=1")')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_compile_blocked(self):
        result = self.sandbox.execute('compile("x=1", "<>", "exec")')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_dunder_import_blocked(self):
        result = self.sandbox.execute('__import__("os")')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    # --- attribute access on forbidden modules ---

    def test_os_attribute_access_blocked(self):
        result = self.sandbox.execute('x = os.getcwd()')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    # --- syntax errors ---

    def test_syntax_error_caught(self):
        result = self.sandbox.execute('def foo(')
        self.assertFalse(result['success'])
        self.assertIn('Syntax error', result['error'])

    # --- setup_code is also validated ---

    def test_forbidden_import_in_setup_code(self):
        result = self.sandbox.execute('print("hi")', setup_code='import os')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])


class TestTimeoutHandling(unittest.TestCase):
    """4.1.3 – Timeout enforcement."""

    def setUp(self):
        self.sandbox = CodeSandbox()

    def test_timeout_on_infinite_loop(self):
        # Use a very short timeout so the test doesn't take long.
        self.sandbox.TIMEOUT = 2
        result = self.sandbox.execute('while True: pass')
        self.assertFalse(result['success'])
        self.assertIn('timed out', result['error'])
        self.assertGreaterEqual(result['execution_time'], 1.0)

    def test_fast_code_does_not_timeout(self):
        result = self.sandbox.execute('print("fast")')
        self.assertTrue(result['success'])
        self.assertLess(result['execution_time'], self.sandbox.TIMEOUT)


class TestResourceLimits(unittest.TestCase):
    """4.1.4 – Resource limit constants and safe environment."""

    def test_memory_limit_constant(self):
        self.assertEqual(CodeSandbox.MEMORY_LIMIT, 50 * 1024 * 1024)

    def test_timeout_constant(self):
        self.assertEqual(CodeSandbox.TIMEOUT, 5)

    def test_safe_env_has_path(self):
        env = CodeSandbox._get_safe_env()
        self.assertIn('PATH', env)

    def test_safe_env_strips_extra_vars(self):
        env = CodeSandbox._get_safe_env()
        # Should only contain our explicit keys.
        self.assertSetEqual(
            set(env.keys()),
            {'PATH', 'PYTHONDONTWRITEBYTECODE', 'PYTHONIOENCODING'},
        )

    def test_forbidden_modules_set(self):
        expected = {
            'os', 'subprocess', 'sys', 'shutil', 'socket',
            'multiprocessing', 'threading', 'ctypes',
        }
        self.assertEqual(CodeSandbox.FORBIDDEN_MODULES, expected)


class TestIndentHelper(unittest.TestCase):
    """Helper function _indent."""

    def test_single_line(self):
        self.assertEqual(_indent('hello'), '    hello')

    def test_multi_line(self):
        result = _indent('a\nb')
        self.assertEqual(result, '    a\n    b')

    def test_custom_spaces(self):
        self.assertEqual(_indent('x', spaces=2), '  x')


if __name__ == '__main__':
    unittest.main()
