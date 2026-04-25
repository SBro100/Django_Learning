"""Additional security-focused tests for the CodeSandbox (Task 10.1.4).

These tests cover bypass attempts and edge cases NOT already covered in
test_executor.py or test_api.py.
"""

import unittest

from apps.code_executor.executor import CodeSandbox


class TestImportObfuscation(unittest.TestCase):
    """Attempts to sneak forbidden imports past AST validation."""

    def setUp(self):
        self.sandbox = CodeSandbox()

    def test_multiple_forbidden_imports_in_one_statement(self):
        """``import os, math`` should be blocked because of 'os'."""
        result = self.sandbox.execute('import os, math')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_from_import_with_alias(self):
        """``from subprocess import run as safe_run`` should still be blocked."""
        result = self.sandbox.execute('from subprocess import run as safe_run')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_import_with_alias(self):
        """``import os as operating_system`` should be blocked."""
        result = self.sandbox.execute('import os as operating_system')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_nested_import_inside_function(self):
        """Forbidden import inside a function body is still caught by AST walk."""
        code = 'def sneaky():\n    import os\nsneaky()'
        result = self.sandbox.execute(code)
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_nested_import_inside_if_block(self):
        """Forbidden import inside an if-block is still caught."""
        code = 'if True:\n    import shutil'
        result = self.sandbox.execute(code)
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])


class TestDangerousBuiltinExpressions(unittest.TestCase):
    """Dangerous builtins used inside expressions / nested calls."""

    def setUp(self):
        self.sandbox = CodeSandbox()

    def test_eval_inside_assignment(self):
        """``x = eval('1+1')`` should be blocked."""
        result = self.sandbox.execute('x = eval("1+1")')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_eval_inside_print(self):
        """``print(eval('1'))`` should be blocked."""
        result = self.sandbox.execute('print(eval("1"))')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_exec_inside_list_comprehension(self):
        """exec() inside a comprehension should be blocked."""
        result = self.sandbox.execute('[exec("x=1") for _ in range(1)]')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_compile_inside_expression(self):
        """compile() nested in another call should be blocked."""
        result = self.sandbox.execute('x = type(compile("1", "", "eval"))')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_dunder_import_inside_getattr(self):
        """``__import__('os')`` inside getattr should be blocked."""
        result = self.sandbox.execute('m = __import__("os")')
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])


class TestStringConcatenationBypass(unittest.TestCase):
    """Attempts to bypass validation via runtime string tricks.

    The AST validator catches static patterns.  Runtime tricks like
    ``getattr(builtins, 'ev'+'al')`` are syntactically valid but the
    sandbox's restricted environment should still limit damage.
    """

    def setUp(self):
        self.sandbox = CodeSandbox()

    def test_direct_builtins_dot_eval_caught(self):
        """Direct ``builtins.eval(...)`` call is caught by the AST checker
        because the attribute 'eval' is in DANGEROUS_BUILTINS."""
        code = 'import builtins\nbuiltins.eval("1+1")'
        result = self.sandbox.execute(code)
        self.assertFalse(result['success'])
        self.assertIn('not allowed', result['error'])

    def test_dynamic_string_concat_not_caught_statically(self):
        """Runtime string concat can't be caught by AST – but code still runs
        in a restricted subprocess, so we just verify it doesn't crash the
        sandbox itself."""
        code = (
            "s = 'ev' + 'al'\n"
            "# This would need runtime enforcement beyond AST\n"
            "print(s)\n"
        )
        result = self.sandbox.execute(code)
        # The code itself is benign (just prints 'eval'), so it should succeed.
        self.assertTrue(result['success'])
        self.assertIn('eval', result['output'])


class TestEdgeCaseBehavior(unittest.TestCase):
    """Edge cases: empty code, comments-only, unicode, deep nesting, large output."""

    def setUp(self):
        self.sandbox = CodeSandbox()

    def test_empty_string_code(self):
        """Empty string should execute without error (no output)."""
        result = self.sandbox.execute('')
        self.assertTrue(result['success'])
        self.assertEqual(result['output'].strip(), '')

    def test_whitespace_only_code(self):
        """Whitespace-only code should succeed with empty output."""
        result = self.sandbox.execute('   \n\n  ')
        self.assertTrue(result['success'])
        self.assertEqual(result['output'].strip(), '')

    def test_comments_only_code(self):
        """Code that is only comments should succeed with empty output."""
        result = self.sandbox.execute('# this is a comment\n# another one')
        self.assertTrue(result['success'])
        self.assertEqual(result['output'].strip(), '')

    def test_unicode_strings(self):
        """Code with unicode characters should execute without crashing."""
        result = self.sandbox.execute('print("Hello \\u4e16\\u754c")')
        self.assertTrue(result['success'])
        # Output encoding varies by platform; just verify it ran and produced output.
        self.assertTrue(len(result['output'].strip()) > 0)

    def test_deeply_nested_code(self):
        """Deeply nested loops/conditions should execute correctly."""
        code = 'x = 0\n'
        for i in range(10):
            code += '    ' * i + f'if True:\n'
        code += '    ' * 10 + 'x = 42\n'
        code += 'print(x)'
        result = self.sandbox.execute(code)
        self.assertTrue(result['success'])
        self.assertIn('42', result['output'])

    def test_large_output(self):
        """Code that generates lots of output should still succeed."""
        code = 'for i in range(500):\n    print(f"line {i}")'
        result = self.sandbox.execute(code)
        self.assertTrue(result['success'])
        self.assertIn('line 0', result['output'])
        self.assertIn('line 499', result['output'])

    def test_multiline_string_with_import_keyword(self):
        """The word 'import os' inside a string literal should NOT be blocked
        because AST analysis only looks at actual import nodes."""
        code = 'x = "import os is a statement"\nprint(x)'
        result = self.sandbox.execute(code)
        self.assertTrue(result['success'])
        self.assertIn('import os is a statement', result['output'])


if __name__ == '__main__':
    unittest.main()
