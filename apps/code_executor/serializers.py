"""Lightweight validation for code execution requests (no DRF dependency)."""


class CodeExecutionSerializer:
    """
    Validates incoming code execution request data.

    Accepts a dict with:
      - code (str, required): The Python source code to execute.
      - module_slug (str, optional): Slug of the related learning module.
      - demo_type (str, optional): Type of demo being executed.
    """

    MAX_CODE_LENGTH = 10_000

    def __init__(self, data: dict):
        self._raw = data or {}
        self._cleaned = {}

    def validate(self) -> dict:
        """
        Validate the input data and return cleaned values.

        Raises ``ValueError`` with a human-readable message on failure.
        """
        code = self._raw.get('code')

        if not code or not isinstance(code, str) or not code.strip():
            raise ValueError('The "code" field is required and must be a non-empty string.')

        if len(code) > self.MAX_CODE_LENGTH:
            raise ValueError(
                f'Code must not exceed {self.MAX_CODE_LENGTH} characters '
                f'(received {len(code)}).'
            )

        self._cleaned['code'] = code

        # Optional fields
        module_slug = self._raw.get('module_slug')
        if module_slug is not None:
            if not isinstance(module_slug, str):
                raise ValueError('"module_slug" must be a string.')
            self._cleaned['module_slug'] = module_slug

        demo_type = self._raw.get('demo_type')
        if demo_type is not None:
            if not isinstance(demo_type, str):
                raise ValueError('"demo_type" must be a string.')
            self._cleaned['demo_type'] = demo_type

        return self._cleaned
