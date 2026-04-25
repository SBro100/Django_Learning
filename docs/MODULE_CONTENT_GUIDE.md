# Module Content Guide

This guide explains how to create and manage learning modules for the Django Learning Dashboard.

## Module Architecture

Each learning module consists of:

- **Module record** — title, slug, description, difficulty, category, estimated time, prerequisites
- **Content sections** — ordered sections within a module, each with a content type
- **Category** — grouping for modules (e.g., Models, Views, Templates, API)

## Content Types

Each `ModuleContent` section has a `content_type` field that determines how it renders:

| Type | Description | Renders As |
|------|-------------|------------|
| `explanation` | Prose text explaining a concept | Formatted paragraphs |
| `code_example` | Text explanation + static code block | Text + syntax-highlighted code with copy button |
| `demo` | Text explanation + interactive code editor | Text + runnable code editor (executes via sandbox) |
| `quiz` | Quiz placeholder | Text + quiz placeholder (future feature) |

## Creating a Module via Management Command

All modules are seeded through management commands in `apps/core/management/commands/`. Follow the existing pattern:

```python
# apps/core/management/commands/seed_my_modules.py

from django.core.management.base import BaseCommand
from apps.core.models import Category, Module, ModuleContent


class Command(BaseCommand):
    help = 'Seed my custom learning modules'

    def handle(self, *args, **options):
        category, _ = Category.objects.get_or_create(
            slug='my-category',
            defaults={
                'name': 'My Category',
                'description': 'Description of this category',
                'order': 10,
            },
        )

        module, created = Module.objects.get_or_create(
            slug='my-module-slug',
            defaults={
                'title': 'My Module Title',
                'description': 'A brief description of what this module covers.',
                'category': category,
                'difficulty': 'beginner',  # beginner | intermediate | advanced
                'estimated_time': 20,       # minutes
                'order': 1,
                'is_published': True,
            },
        )

        if created:
            self._build_sections(module)
            self.stdout.write(self.style.SUCCESS('Created: My Module Title'))
        else:
            self.stdout.write('Skipped (exists): My Module Title')

    def _build_sections(self, module):
        # Section 1: Explanation
        ModuleContent.objects.create(
            module=module,
            title='Introduction',
            content_type='explanation',
            content='This section explains the core concept...',
            order=1,
        )

        # Section 2: Code Example
        ModuleContent.objects.create(
            module=module,
            title='Basic Example',
            content_type='code_example',
            content='Here is how you define a model:',
            code_snippet='from django.db import models\n\nclass Book(models.Model):\n    title = models.CharField(max_length=200)',
            order=2,
        )

        # Section 3: Interactive Demo
        ModuleContent.objects.create(
            module=module,
            title='Try It Yourself',
            content_type='demo',
            content='Modify the code below and click Run to see the output.',
            code_snippet='print("Hello from the sandbox!")',
            order=3,
        )
```

## Difficulty Levels

| Level | Slug | Color | Target Audience |
|-------|------|-------|-----------------|
| Beginner | `beginner` | Green | New to Django |
| Intermediate | `intermediate` | Yellow | Familiar with basics |
| Advanced | `advanced` | Red | Experienced developers |

## Existing Modules

### Beginner
- Models and Migrations — field types, relationships, migration commands
- Views and URL Patterns — FBVs, CBVs, URL routing
- Templates and Static Files — template language, inheritance, static files
- Admin Interface — admin configuration, inline editing, custom actions

### Intermediate
- Forms and Validation — form builder, validators, error handling
- Authentication and Authorization — login/registration, permissions
- Class-Based Views — CBV vs FBV, MRO, mixins
- REST API — DRF serializers, viewsets, authentication
- Middleware — middleware chain, custom middleware, request/response flow

### Advanced
- Signals and Receivers — signal flow, custom signals
- Caching and Performance — cache strategies, invalidation
- Testing — test runner, model/view/API tests, coverage
- Security — CSRF, XSS prevention, security checklist
- Async Django — async views, Celery tasks, WebSockets

## Prerequisites System

Modules can declare prerequisites via the `prerequisites` ManyToManyField. These appear on the module detail page as linked pills, guiding learners through a recommended path.

```python
# In your seed command, after creating modules:
advanced_module.prerequisites.add(beginner_module)
```

## Code Sandbox Constraints

Interactive demos (`content_type='demo'`) execute code through the sandboxed executor. Keep these constraints in mind:

- **Timeout:** 5 seconds max execution time
- **Forbidden imports:** `os`, `subprocess`, `sys`, `shutil`, `socket`, `multiprocessing`, `threading`, `ctypes`
- **No `eval()` or `exec()`** calls allowed
- **Memory limit:** 50 MB
- Code runs in an isolated subprocess with a restricted environment

## Adding a New Category

```python
Category.objects.get_or_create(
    slug='my-new-category',
    defaults={
        'name': 'My New Category',
        'icon': 'icon-class-name',  # optional icon identifier
        'description': 'What this category covers',
        'order': 20,  # controls display order
    },
)
```

## Template Components

Module content renders through these template components:

| Component | Path | Used For |
|-----------|------|----------|
| Content Section | `templates/components/content_section.html` | Dispatches rendering by content_type |
| Code Example | `templates/components/code_example.html` | Static code with syntax highlighting + copy |
| Code Editor | `templates/components/code_editor.html` | Interactive editor with Run/Reset |
| Difficulty Badge | `templates/components/difficulty_badge.html` | Color-coded difficulty pill |

## Running Seed Commands

```bash
# Seed all modules
python manage.py seed_beginner_modules
python manage.py seed_intermediate_modules
python manage.py seed_advanced_modules

# Seed badges (depends on modules existing)
python manage.py seed_badges

# Recalculate leaderboard after seeding
python manage.py recalculate_leaderboard
```
