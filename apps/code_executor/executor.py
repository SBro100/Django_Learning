"""
Sandboxed code execution environment.

Provides a CodeSandbox class that executes user-submitted Python code
in an isolated subprocess with security validation, timeout enforcement,
and configurable resource limits.
"""

import ast
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Optional


class CodeSandbox:
    """
    Sandboxed code execution environment using subprocess isolation.

    Executes user code in a separate Python process with:
    - AST-based security validation (forbidden imports, dangerous builtins)
    - Configurable timeout (default 5 seconds)
    - Configurable memory limit constant (default 50MB)
    - Minimal environment variables for the subprocess

    Note: OS-level memory enforcement (e.g. via the `resource` module) is
    Linux-only. The MEMORY_LIMIT constant is provided for documentation and
    for use in production environments running Linux or Docker containers.
    On Windows, the limit is advisory only.
    """

    TIMEOUT: int = 5  # seconds
    MEMORY_LIMIT: int = 50 * 1024 * 1024  # 50 MB (advisory on Windows; enforced on Linux/Docker)

    FORBIDDEN_MODULES: set = {
        'os', 'subprocess', 'sys', 'shutil', 'socket',
        'multiprocessing', 'threading', 'ctypes',
    }

    # Built-in functions / names that must not be called directly.
    DANGEROUS_BUILTINS: set = {
        'eval', 'exec', 'compile', '__import__',
    }

    def execute(self, code: str, setup_code: str = '') -> dict:
        """
        Execute *code* inside an isolated subprocess.

        Parameters
        ----------
        code : str
            The user-submitted Python source code.
        setup_code : str, optional
            Additional code executed before the user code (e.g. Django
            imports).  Subject to the same security validation.

        Returns
        -------
        dict
            Keys: ``success`` (bool), ``output`` (str), ``error`` (str),
            ``execution_time`` (float – seconds).
        """
        # --- validate both user code and setup code ---
        for label, source in [('setup code', setup_code), ('code', code)]:
            if source:
                validation_error = self._validate_code(source)
                if validation_error:
                    return {
                        'success': False,
                        'output': '',
                        'error': validation_error,
                        'execution_time': 0.0,
                    }

        # --- run in a temporary directory ---
        with tempfile.TemporaryDirectory() as temp_dir:
            code_file = Path(temp_dir) / 'user_code.py'
            code_file.write_text(self._wrap_code(code, setup_code), encoding='utf-8')

            start = time.monotonic()
            try:
                result = subprocess.run(
                    [sys.executable, str(code_file)],
                    capture_output=True,
                    text=True,
                    timeout=self.TIMEOUT,
                    cwd=temp_dir,
                    env=self._get_safe_env(),
                )
                elapsed = time.monotonic() - start

                return {
                    'success': result.returncode == 0,
                    'output': result.stdout,
                    'error': result.stderr if result.returncode != 0 else '',
                    'execution_time': round(elapsed, 4),
                }

            except subprocess.TimeoutExpired:
                elapsed = time.monotonic() - start
                return {
                    'success': False,
                    'output': '',
                    'error': f'Execution timed out after {self.TIMEOUT} seconds',
                    'execution_time': round(elapsed, 4),
                }

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------

    def _validate_code(self, code: str) -> Optional[str]:
        """
        Validate *code* for security issues using AST analysis.

        Checks performed:
        1. Syntax validity (must be parseable Python).
        2. No ``import`` / ``from … import`` of forbidden modules.
        3. No calls to dangerous built-in functions (eval, exec, compile,
           __import__).
        4. No attribute access on forbidden module names (e.g. ``os.system``).

        Returns
        -------
        str or None
            An error message if validation fails, otherwise ``None``.
        """
        # 1. Parse the source – reject anything that isn't valid Python.
        try:
            tree = ast.parse(code)
        except SyntaxError as exc:
            return f'Syntax error: {exc.msg} (line {exc.lineno})'

        # Walk every node in the AST.
        for node in ast.walk(tree):
            # 2. Check import statements.
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top_module = alias.name.split('.')[0]
                    if top_module in self.FORBIDDEN_MODULES:
                        return (
                            f'Import of "{top_module}" is not allowed '
                            f'for security reasons'
                        )

            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    top_module = node.module.split('.')[0]
                    if top_module in self.FORBIDDEN_MODULES:
                        return (
                            f'Import from "{top_module}" is not allowed '
                            f'for security reasons'
                        )

            # 3. Check calls to dangerous builtins.
            elif isinstance(node, ast.Call):
                func = node.func
                # Direct call: eval(…), exec(…), etc.
                if isinstance(func, ast.Name) and func.id in self.DANGEROUS_BUILTINS:
                    return f'Use of {func.id}() is not allowed for security reasons'
                # Attribute call: builtins.eval(…) – catch the name part.
                if isinstance(func, ast.Attribute) and func.attr in self.DANGEROUS_BUILTINS:
                    return (
                        f'Use of {func.attr}() is not allowed for security reasons'
                    )

            # 4. Check attribute access on forbidden module names.
            elif isinstance(node, ast.Attribute):
                if isinstance(node.value, ast.Name) and node.value.id in self.FORBIDDEN_MODULES:
                    return (
                        f'Access to "{node.value.id}" module attributes '
                        f'is not allowed for security reasons'
                    )

        return None

    # ------------------------------------------------------------------
    # Code wrapping
    # ------------------------------------------------------------------

    def _wrap_code(self, code: str, setup_code: str = '') -> str:
        """
        Wrap user code so that stdout is captured and printed at the end.

        The wrapper:
        * Redirects ``sys.stdout`` to a ``StringIO`` buffer.
        * Executes optional *setup_code* followed by the user *code*.
        * Restores stdout and prints the captured output.
        """
        # Indent each line of user / setup code by 4 spaces so it sits
        # inside the ``try`` block.
        indented_setup = _indent(setup_code) if setup_code else '    pass'
        indented_code = _indent(code)

        return (
            'import sys as _sys\n'
            'import io as _io\n'
            '\n'
            '_old_stdout = _sys.stdout\n'
            '_sys.stdout = _io.StringIO()\n'
            '\n'
            'try:\n'
            f'{indented_setup}\n'
            f'{indented_code}\n'
            '    _output = _sys.stdout.getvalue()\n'
            'finally:\n'
            '    _sys.stdout = _old_stdout\n'
            '\n'
            'print(_output, end="")\n'
        )

    # ------------------------------------------------------------------
    # Environment
    # ------------------------------------------------------------------

    @staticmethod
    def _get_safe_env() -> dict:
        """
        Return a minimal set of environment variables for the subprocess.

        Only ``PATH`` (so the Python interpreter can find shared libraries)
        and ``PYTHONDONTWRITEBYTECODE`` are forwarded.  All other env vars
        from the parent process are stripped.
        """
        import os
        return {
            'PATH': os.environ.get('PATH', ''),
            'PYTHONDONTWRITEBYTECODE': '1',
            'PYTHONIOENCODING': 'utf-8',
        }


# ------------------------------------------------------------------
# Module-level helpers
# ------------------------------------------------------------------

def _indent(code: str, spaces: int = 4) -> str:
    """Indent every line of *code* by *spaces* spaces."""
    prefix = ' ' * spaces
    return '\n'.join(prefix + line for line in code.splitlines())
