"""
Management command to seed beginner modules with educational content,
interactive demos, and reference material.
"""

from django.core.management.base import BaseCommand

from apps.core.models import Category, Module, ModuleContent


class Command(BaseCommand):
    help = "Seed beginner modules with content."

    def handle(self, *args, **options):
        self._seed_models_module()
        self._seed_views_module()
        self._seed_templates_module()
        self._seed_admin_module()

    # ==================================================================
    # Models and Migrations module
    # ==================================================================

    def _seed_models_module(self):
        self.stdout.write("Seeding Models and Migrations module...")

        # 1. Create or get the "Models" category
        category, created = Category.objects.get_or_create(
            slug="models",
            defaults={
                "name": "Models",
                "icon": "database",
                "description": "Learn how Django models map Python classes to database tables.",
                "order": 1,
            },
        )
        status = "Created" if created else "Already exists"
        self.stdout.write(f"  Category 'Models': {status}")

        # 2. Create or get the module
        module, created = Module.objects.get_or_create(
            slug="models-and-migrations",
            defaults={
                "title": "Models and Migrations",
                "description": (
                    "Learn how to define database schemas using Django models, "
                    "explore common field types and relationships, and understand "
                    "how migrations keep your database in sync with your code."
                ),
                "category": category,
                "difficulty": "beginner",
                "order": 1,
                "estimated_time": 45,
                "is_published": True,
            },
        )
        status = "Created" if created else "Already exists"
        self.stdout.write(f"  Module 'Models and Migrations': {status}")

        # 3. Clear existing content so the command is re-runnable
        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        # 4. Build all content sections
        sections = self._build_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    # ------------------------------------------------------------------
    # Content builders
    # ------------------------------------------------------------------

    def _build_sections(self, module):
        """Return a list of ModuleContent instances (unsaved) in order."""
        return [
            self._section_what_are_models(module),
            self._section_your_first_model(module),
            self._section_model_builder(module),
            self._section_field_type_reference(module),
            self._section_model_relationships(module),
            self._section_relationship_visualizer(module),
            self._section_migrations_explained(module),
            self._section_migration_commands(module),
        ]

    # 1. What are Django Models? (explanation)
    def _section_what_are_models(self, module):
        return ModuleContent(
            module=module,
            title="What are Django Models?",
            content_type="explanation",
            order=1,
            content=(
                "Django models are Python classes that define the structure of your "
                "database tables. Each model maps to a single table, and each "
                "attribute on the model maps to a column in that table. This "
                "approach is called an Object-Relational Mapper (ORM) because it "
                "lets you work with database rows as regular Python objects.\n\n"
                "Every model you write inherits from django.db.models.Model. "
                "Django reads your model definitions and automatically creates the "
                "SQL needed to build the corresponding tables. You never have to "
                "write raw SQL for basic CRUD operations — the ORM handles it for "
                "you.\n\n"
                "Here is the basic pattern:\n\n"
                "• Each model class = one database table\n"
                "• Each class attribute = one column\n"
                "• Each instance of the class = one row\n\n"
                "For example, a model called BlogPost with a title attribute "
                "creates a table with a title column. When you save a BlogPost "
                "instance, Django inserts a new row into that table."
            ),
        )

    # 2. Your First Model (code_example)
    def _section_your_first_model(self, module):
        return ModuleContent(
            module=module,
            title="Your First Model",
            content_type="code_example",
            order=2,
            content=(
                "Below is a simple Django model that represents a book in a "
                "library. Notice how each field type describes the kind of data "
                "the column will hold. CharField stores short text, "
                "IntegerField stores whole numbers, and DateTimeField stores "
                "timestamps.\n\n"
                "The __str__ method tells Django how to display the object in "
                "the admin and shell. The Meta class lets you set options like "
                "default ordering."
            ),
            code_snippet=(
                "from django.db import models\n\n\n"
                "class Book(models.Model):\n"
                '    title = models.CharField(max_length=200)\n'
                '    author = models.CharField(max_length=100)\n'
                '    pages = models.IntegerField()\n'
                '    published_at = models.DateTimeField()\n'
                '    is_available = models.BooleanField(default=True)\n\n'
                '    class Meta:\n'
                "        ordering = ['title']\n\n"
                '    def __str__(self):\n'
                '        return f"{self.title} by {self.author}"'
            ),
        )

    # 3. Model Builder (demo)
    def _section_model_builder(self, module):
        return ModuleContent(
            module=module,
            title="Model Builder",
            content_type="demo",
            order=3,
            content=(
                "Time to build your own model! The editor below simulates "
                "Django's model system in plain Python. Try changing the "
                "BlogPost class — rename it, add new fields, or remove "
                "existing ones. Click Run to see the model you built.\n\n"
                "Supported field helpers: CharField, IntegerField, "
                "DateTimeField, ForeignKey, TextField, and BooleanField."
            ),
            code_snippet=(
                "# Try defining your own Django model!\n"
                "# (This runs as plain Python - we simulate the model definition)\n\n"
                "class models:\n"
                '    """Simulated Django models module"""\n'
                "    class Field:\n"
                "        def __init__(self, name, **kwargs):\n"
                "            self.name = name\n"
                "            self.kwargs = kwargs\n"
                "        def __repr__(self):\n"
                "            params = ', '.join(f'{k}={v!r}' for k, v in self.kwargs.items())\n"
                "            return f'{self.name}({params})'\n\n"
                "    @staticmethod\n"
                "    def CharField(**kwargs): return models.Field('CharField', **kwargs)\n"
                "    @staticmethod\n"
                "    def IntegerField(**kwargs): return models.Field('IntegerField', **kwargs)\n"
                "    @staticmethod\n"
                "    def DateTimeField(**kwargs): return models.Field('DateTimeField', **kwargs)\n"
                "    @staticmethod\n"
                "    def ForeignKey(to, **kwargs): return models.Field('ForeignKey', to=to, **kwargs)\n"
                "    @staticmethod\n"
                "    def TextField(**kwargs): return models.Field('TextField', **kwargs)\n"
                "    @staticmethod\n"
                "    def BooleanField(**kwargs): return models.Field('BooleanField', **kwargs)\n\n"
                "class ModelMeta(type):\n"
                "    def __new__(mcs, name, bases, namespace):\n"
                "        fields = {k: v for k, v in namespace.items() if isinstance(v, models.Field)}\n"
                "        cls = super().__new__(mcs, name, bases, namespace)\n"
                "        cls._fields = fields\n"
                "        return cls\n\n"
                "class Model(metaclass=ModelMeta):\n"
                "    pass\n\n"
                "# Define your model here!\n"
                "class BlogPost(Model):\n"
                "    title = models.CharField(max_length=200)\n"
                "    content = models.TextField()\n"
                "    published = models.BooleanField(default=False)\n"
                "    created_at = models.DateTimeField(auto_now_add=True)\n\n"
                "# See what you built:\n"
                "print(f'Model: {BlogPost.__name__}')\n"
                "print(f'Fields ({len(BlogPost._fields)}):')\n"
                "for name, field in BlogPost._fields.items():\n"
                "    print(f'  - {name}: {field}')"
            ),
        )

    # 4. Field Type Reference (code_example)
    def _section_field_type_reference(self, module):
        return ModuleContent(
            module=module,
            title="Field Type Reference",
            content_type="code_example",
            order=4,
            content=(
                "Django provides a rich set of field types. Here are the ones "
                "you will use most often:\n\n"
                "Text fields:\n"
                "• CharField — short text (requires max_length)\n"
                "• TextField — long text, no length limit\n"
                "• EmailField — text validated as an email address\n"
                "• URLField — text validated as a URL\n"
                "• SlugField — URL-friendly text (letters, numbers, hyphens)\n\n"
                "Number fields:\n"
                "• IntegerField — whole numbers\n"
                "• FloatField — decimal numbers\n"
                "• BooleanField — True / False\n\n"
                "Date and time fields:\n"
                "• DateTimeField — date and time\n"
                "• DateField — date only\n\n"
                "File fields:\n"
                "• FileField — any uploaded file\n"
                "• ImageField — uploaded image (validates image format)\n\n"
                "Relationship fields:\n"
                "• ForeignKey — many-to-one relationship\n"
                "• ManyToManyField — many-to-many relationship\n"
                "• OneToOneField — one-to-one relationship\n\n"
                "The code snippet below shows each field in action."
            ),
            code_snippet=(
                "from django.db import models\n\n\n"
                "class Profile(models.Model):\n"
                "    # Text fields\n"
                '    name = models.CharField(max_length=100)\n'
                '    bio = models.TextField(blank=True)\n'
                '    email = models.EmailField(unique=True)\n'
                '    website = models.URLField(blank=True)\n'
                '    username = models.SlugField(unique=True)\n\n'
                "    # Number fields\n"
                '    age = models.IntegerField()\n'
                '    rating = models.FloatField(default=0.0)\n'
                '    is_active = models.BooleanField(default=True)\n\n'
                "    # Date / time fields\n"
                '    created_at = models.DateTimeField(auto_now_add=True)\n'
                '    birthday = models.DateField(null=True, blank=True)\n\n'
                "    # File fields\n"
                "    resume = models.FileField(upload_to='resumes/')\n"
                "    avatar = models.ImageField(upload_to='avatars/')\n\n"
                "    # Relationship fields\n"
                "    company = models.ForeignKey(\n"
                "        'Company', on_delete=models.CASCADE\n"
                "    )\n"
                "    skills = models.ManyToManyField('Skill', blank=True)\n"
                "    user = models.OneToOneField(\n"
                "        'auth.User', on_delete=models.CASCADE\n"
                "    )"
            ),
        )

    # 5. Model Relationships (explanation)
    def _section_model_relationships(self, module):
        return ModuleContent(
            module=module,
            title="Model Relationships",
            content_type="explanation",
            order=5,
            content=(
                "Real applications rarely have isolated tables. Django gives you "
                "three field types to express relationships between models.\n\n"
                "ForeignKey (Many-to-One)\n"
                "Use ForeignKey when many rows in one table point to a single row "
                "in another. For example, many Articles belong to one Author. "
                "Django adds a column like author_id to the Article table and "
                "creates a reverse accessor (author.article_set) automatically.\n\n"
                "ManyToManyField (Many-to-Many)\n"
                "Use ManyToManyField when rows on both sides can relate to "
                "multiple rows on the other side. For example, an Article can "
                "have many Tags, and a Tag can appear on many Articles. Django "
                "creates a hidden join table behind the scenes to store these "
                "links.\n\n"
                "OneToOneField (One-to-One)\n"
                "Use OneToOneField when each row in one table maps to exactly "
                "one row in another. A common pattern is a Profile that extends "
                "the built-in User model. Under the hood it works like a "
                "ForeignKey with unique=True.\n\n"
                "Tip: Always set on_delete on ForeignKey and OneToOneField to "
                "tell Django what to do when the referenced row is deleted. "
                "The most common choices are CASCADE (delete the related row too) "
                "and PROTECT (prevent deletion)."
            ),
        )

    # 6. Relationship Visualizer (demo)
    def _section_relationship_visualizer(self, module):
        return ModuleContent(
            module=module,
            title="Relationship Visualizer",
            content_type="demo",
            order=6,
            content=(
                "This interactive demo lets you define related models and "
                "instantly see an ASCII diagram of how they connect. Try "
                "adding new models or changing the relationships, then click "
                "Run to update the diagram."
            ),
            code_snippet=(
                "# Model Relationship Visualizer\n"
                "# Define models and see how they relate!\n\n"
                "class ModelDef:\n"
                "    def __init__(self, name, fields=None, relations=None):\n"
                "        self.name = name\n"
                "        self.fields = fields or []\n"
                "        self.relations = relations or []\n\n"
                "# Define some related models\n"
                'author = ModelDef("Author", fields=["name", "email", "bio"])\n'
                'category = ModelDef("Category", fields=["name", "slug"])\n'
                'tag = ModelDef("Tag", fields=["name"])\n'
                'article = ModelDef("Article",\n'
                '    fields=["title", "content", "published_date"],\n'
                "    relations=[\n"
                '        ("ForeignKey", "Author", "author"),\n'
                '        ("ForeignKey", "Category", "category"),\n'
                '        ("ManyToMany", "Tag", "tags"),\n'
                "    ]\n"
                ")\n"
                'comment = ModelDef("Comment",\n'
                '    fields=["text", "created_at"],\n'
                "    relations=[\n"
                '        ("ForeignKey", "Article", "article"),\n'
                '        ("ForeignKey", "Author", "author"),\n'
                "    ]\n"
                ")\n\n"
                "models = [author, category, tag, article, comment]\n\n"
                "# Print the relationship diagram\n"
                "print('=' * 50)\n"
                "print('  MODEL RELATIONSHIP DIAGRAM')\n"
                "print('=' * 50)\n"
                "for m in models:\n"
                "    print(f'\\n\\u250c{\"\\u2500\" * (len(m.name) + 2)}\\u2510')\n"
                "    print(f'\\u2502 {m.name} \\u2502')\n"
                "    print(f'\\u251c{\"\\u2500\" * (len(m.name) + 2)}\\u2524')\n"
                "    for f in m.fields:\n"
                "        print(f'\\u2502 {f:<{len(m.name) + 1}}\\u2502')\n"
                "    print(f'\\u2514{\"\\u2500\" * (len(m.name) + 2)}\\u2518')\n"
                "    for rel_type, target, field_name in m.relations:\n"
                "        arrow = '\\u2500\\u2500FK\\u2500\\u2500>' if rel_type == 'ForeignKey' else '\\u2500\\u2500M2M\\u2500\\u2500>'\n"
                "        print(f'  {field_name}: {arrow} {target}')\n\n"
                "print('\\n\\nRelationship Summary:')\n"
                "print('-' * 40)\n"
                "for m in models:\n"
                "    for rel_type, target, field_name in m.relations:\n"
                "        if rel_type == 'ForeignKey':\n"
                "            print(f'  {m.name}.{field_name} \\u2192 {target} (Many-to-One)')\n"
                "        else:\n"
                "            print(f'  {m.name}.{field_name} \\u2194 {target} (Many-to-Many)')"
            ),
        )

    # 7. Migrations Explained (explanation)
    def _section_migrations_explained(self, module):
        return ModuleContent(
            module=module,
            title="Migrations Explained",
            content_type="explanation",
            order=7,
            content=(
                "Migrations are Django's way of keeping your database schema in "
                "sync with your model definitions. Every time you add, change, or "
                "remove a field, Django can generate a migration file that "
                "describes the change.\n\n"
                "The workflow looks like this:\n\n"
                "1. Edit your models (add a field, create a new model, etc.)\n"
                "2. Run python manage.py makemigrations — Django compares your "
                "models to the last known state and creates a migration file.\n"
                "3. Run python manage.py migrate — Django applies the migration "
                "to your database, running the necessary ALTER TABLE or CREATE "
                "TABLE statements.\n\n"
                "Migration files live in each app's migrations/ directory. They "
                "are numbered sequentially (0001_initial.py, 0002_add_field.py, "
                "etc.) and form a chain of dependencies so Django knows the "
                "correct order to apply them.\n\n"
                "Why migrations matter:\n"
                "• They let multiple developers share schema changes through "
                "version control.\n"
                "• They provide a history of every change to your database.\n"
                "• They make it possible to roll back to a previous state.\n"
                "• They work across different database backends (SQLite, "
                "PostgreSQL, MySQL) without changing your code."
            ),
        )

    # 8. Migration Commands (code_example)
    def _section_migration_commands(self, module):
        return ModuleContent(
            module=module,
            title="Migration Commands",
            content_type="code_example",
            order=8,
            content=(
                "Here are the key management commands for working with "
                "migrations. You will use makemigrations and migrate most "
                "often, but the others are handy for debugging and "
                "inspecting what Django is doing under the hood."
            ),
            code_snippet=(
                "# Create migrations for model changes\n"
                "python manage.py makemigrations\n\n"
                "# Create migrations for a specific app\n"
                "python manage.py makemigrations myapp\n\n"
                "# Apply all pending migrations\n"
                "python manage.py migrate\n\n"
                "# Apply migrations for a specific app\n"
                "python manage.py migrate myapp\n\n"
                "# Show which migrations have been applied\n"
                "python manage.py showmigrations\n\n"
                "# Show the SQL that a migration will run\n"
                "python manage.py sqlmigrate myapp 0001\n\n"
                "# Roll back to a specific migration\n"
                "python manage.py migrate myapp 0001\n\n"
                "# Roll back all migrations for an app\n"
                "python manage.py migrate myapp zero"
            ),
        )

    # ==================================================================
    # Views and URL Patterns module
    # ==================================================================

    def _seed_views_module(self):
        self.stdout.write("Seeding Views and URL Patterns module...")

        # 1. Create or get the "Views" category
        category, created = Category.objects.get_or_create(
            slug="views",
            defaults={
                "name": "Views",
                "icon": "eye",
                "description": (
                    "Learn how Django views handle HTTP requests and how "
                    "URL patterns route requests to the right view."
                ),
                "order": 2,
            },
        )
        status = "Created" if created else "Already exists"
        self.stdout.write(f"  Category 'Views': {status}")

        # 2. Create or get the module
        module, created = Module.objects.get_or_create(
            slug="views-and-urls",
            defaults={
                "title": "Views and URL Patterns",
                "description": (
                    "Learn how to handle HTTP requests with Django views, "
                    "define URL patterns to route requests, and understand "
                    "the request/response lifecycle that powers every Django app."
                ),
                "category": category,
                "difficulty": "beginner",
                "order": 2,
                "estimated_time": 40,
                "is_published": True,
            },
        )
        status = "Created" if created else "Already exists"
        self.stdout.write(f"  Module 'Views and URL Patterns': {status}")

        # 3. Clear existing content so the command is re-runnable
        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        # 4. Build all content sections
        sections = self._build_views_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_views_sections(self, module):
        """Return a list of ModuleContent instances for the Views module."""
        return [
            self._section_what_are_views(module),
            self._section_function_based_views(module),
            self._section_url_pattern_builder(module),
            self._section_url_dispatcher_visualization(module),
            self._section_class_based_views_overview(module),
            self._section_common_view_patterns(module),
            self._section_url_configuration_best_practices(module),
        ]

    # 1. What are Views? (explanation)
    def _section_what_are_views(self, module):
        return ModuleContent(
            module=module,
            title="What are Views?",
            content_type="explanation",
            order=1,
            content=(
                "In Django, a view is a Python function (or class) that receives "
                "an HTTP request and returns an HTTP response. Views are the heart "
                "of your application logic — they decide what data to fetch, how "
                "to process it, and what to send back to the browser.\n\n"
                "The request/response cycle works like this:\n\n"
                "1. A user's browser sends an HTTP request to a URL.\n"
                "2. Django's URL dispatcher matches the URL to a pattern.\n"
                "3. The matched pattern calls the associated view.\n"
                "4. The view receives the request, does its work, and returns "
                "an HTTP response.\n"
                "5. Django sends the response back to the browser.\n\n"
                "Django supports two styles of views:\n\n"
                "Function-Based Views (FBVs) are plain Python functions that "
                "take a request object as their first argument and return a "
                "response. They are simple, explicit, and easy to understand.\n\n"
                "Class-Based Views (CBVs) are Python classes that provide "
                "methods for each HTTP verb (get, post, etc.). They promote "
                "code reuse through inheritance and mixins, and Django ships "
                "with many generic CBVs for common patterns like listing "
                "objects or displaying a detail page."
            ),
        )

    # 2. Function-Based Views (code_example)
    def _section_function_based_views(self, module):
        return ModuleContent(
            module=module,
            title="Function-Based Views",
            content_type="code_example",
            order=2,
            content=(
                "Function-based views are the simplest way to handle requests "
                "in Django. Each view is a regular Python function that accepts "
                "an HttpRequest and returns an HttpResponse.\n\n"
                "Below are three common patterns: returning a plain response, "
                "rendering a template, and handling both GET and POST methods "
                "in a single view."
            ),
            code_snippet=(
                "from django.http import HttpResponse\n"
                "from django.shortcuts import render, redirect\n\n\n"
                "# 1. Simple response\n"
                "def home(request):\n"
                '    return HttpResponse("Welcome to my site!")\n\n\n'
                "# 2. Rendering a template\n"
                "def article_list(request):\n"
                "    articles = Article.objects.all()\n"
                "    return render(request, 'articles/list.html', {\n"
                "        'articles': articles,\n"
                "    })\n\n\n"
                "# 3. Handling GET and POST\n"
                "def contact(request):\n"
                "    if request.method == 'POST':\n"
                "        form = ContactForm(request.POST)\n"
                "        if form.is_valid():\n"
                "            form.save()\n"
                "            return redirect('contact-success')\n"
                "    else:\n"
                "        form = ContactForm()\n"
                "    return render(request, 'contact.html', {'form': form})"
            ),
        )

    # 3. URL Pattern Builder (demo)
    def _section_url_pattern_builder(self, module):
        return ModuleContent(
            module=module,
            title="URL Pattern Builder",
            content_type="demo",
            order=3,
            content=(
                "Time to build your own URL patterns! The editor below "
                "simulates Django's URL routing system in plain Python. "
                "Define URL patterns with path converters like <int:pk> or "
                "<slug:slug>, then test URLs to see which view handles them.\n\n"
                "Try adding new patterns or changing the test URLs, then "
                "click Run to see the results."
            ),
            code_snippet=(
                "# URL Pattern Builder\n"
                "# Define URL patterns and test which view handles a given URL!\n\n"
                "import re\n\n"
                "class URLPattern:\n"
                "    def __init__(self, pattern, view_name, name=None):\n"
                "        self.pattern = pattern\n"
                "        self.view_name = view_name\n"
                "        self.name = name or view_name\n"
                "        # Convert Django-style patterns to regex\n"
                "        regex = pattern\n"
                "        regex = re.sub(r'<int:(\\w+)>', r'(?P<\\1>[0-9]+)', regex)\n"
                "        regex = re.sub(r'<str:(\\w+)>', r'(?P<\\1>[^/]+)', regex)\n"
                "        regex = re.sub(r'<slug:(\\w+)>', r'(?P<\\1>[-a-zA-Z0-9_]+)', regex)\n"
                "        self.regex = re.compile(f'^{regex}$')\n\n"
                "def resolve(url, patterns):\n"
                "    for p in patterns:\n"
                "        match = p.regex.match(url)\n"
                "        if match:\n"
                "            return p, match.groupdict()\n"
                "    return None, {}\n\n"
                "# Define your URL patterns here!\n"
                "urlpatterns = [\n"
                "    URLPattern('', 'home_view', name='home'),\n"
                "    URLPattern('about/', 'about_view', name='about'),\n"
                "    URLPattern('articles/', 'article_list', name='article-list'),\n"
                "    URLPattern('articles/<int:pk>/', 'article_detail', name='article-detail'),\n"
                "    URLPattern('articles/<slug:slug>/', 'article_by_slug', name='article-slug'),\n"
                "    URLPattern('users/<str:username>/', 'user_profile', name='user-profile'),\n"
                "]\n\n"
                "# Print registered patterns\n"
                "print('Registered URL Patterns:')\n"
                "print('-' * 50)\n"
                "for p in urlpatterns:\n"
                "    print(f'  {p.pattern:<35} -> {p.view_name}')\n\n"
                "# Test some URLs\n"
                "test_urls = ['', 'about/', 'articles/', 'articles/42/', "
                "'articles/my-first-post/', 'users/alice/', 'unknown/']\n\n"
                "print('\\nURL Resolution Tests:')\n"
                "print('=' * 50)\n"
                "for url in test_urls:\n"
                "    pattern, kwargs = resolve(url, urlpatterns)\n"
                "    if pattern:\n"
                "        args_str = ', '.join(f'{k}={v!r}' for k, v in kwargs.items())\n"
                "        print(f'  /{url:<30} -> {pattern.view_name}({args_str})')\n"
                "    else:\n"
                "        print(f'  /{url:<30} -> 404 Not Found')"
            ),
        )

    # 4. URL Dispatcher Visualization (demo)
    def _section_url_dispatcher_visualization(self, module):
        return ModuleContent(
            module=module,
            title="URL Dispatcher Visualization",
            content_type="demo",
            order=4,
            content=(
                "This demo simulates the full request lifecycle in Django. "
                "When a URL comes in, it passes through the middleware chain, "
                "hits the URL resolver, reaches a view, and travels back "
                "through middleware as a response.\n\n"
                "Try changing the test URLs to see how Django handles "
                "different routes, including 404 errors for unmatched paths."
            ),
            code_snippet=(
                "# Django URL Dispatcher - Request Flow Visualization\n\n"
                "import re\n\n"
                "class Request:\n"
                "    def __init__(self, method, path):\n"
                "        self.method = method\n"
                "        self.path = path\n"
                "        self.META = {'SERVER_NAME': 'localhost', 'SERVER_PORT': '8000'}\n\n"
                "class Response:\n"
                "    def __init__(self, status, content, view_name=''):\n"
                "        self.status = status\n"
                "        self.content = content\n"
                "        self.view_name = view_name\n\n"
                "def simulate_request(method, path):\n"
                "    request = Request(method, path)\n"
                "    steps = []\n\n"
                "    steps.append(f'1. INCOMING REQUEST: {method} /{path}')\n"
                "    steps.append(f'2. MIDDLEWARE CHAIN:')\n"
                "    steps.append(f'   -> SecurityMiddleware (checks HTTPS)')\n"
                "    steps.append(f'   -> SessionMiddleware (loads session)')\n"
                "    steps.append(f'   -> CommonMiddleware (normalizes URL)')\n"
                "    steps.append(f'   -> CsrfViewMiddleware (checks CSRF token)')\n"
                "    steps.append(f'   -> AuthenticationMiddleware (loads user)')\n\n"
                "    # Simple URL routing\n"
                "    routes = {\n"
                "        '': ('home_view', 'Welcome to Django!'),\n"
                "        'about/': ('about_view', 'About this site'),\n"
                "        'contact/': ('contact_view', 'Contact us'),\n"
                "    }\n\n"
                "    # Check for dynamic patterns\n"
                "    dynamic_routes = [\n"
                "        (r'articles/(\\d+)/', 'article_detail', 'Article #{}'),\n"
                "        (r'users/([^/]+)/', 'user_profile', 'Profile: {}'),\n"
                "    ]\n\n"
                "    view_name = None\n"
                "    content = None\n\n"
                "    if path in routes:\n"
                "        view_name, content = routes[path]\n"
                "    else:\n"
                "        for pattern, vname, template in dynamic_routes:\n"
                "            m = re.match(pattern, path)\n"
                "            if m:\n"
                "                view_name = vname\n"
                "                content = template.format(m.group(1))\n"
                "                break\n\n"
                "    if view_name:\n"
                "        steps.append(f'3. URL RESOLVER: /{path}')\n"
                "        steps.append(f'   Pattern matched! -> {view_name}')\n"
                "        steps.append(f'4. VIEW EXECUTION: {view_name}(request)')\n"
                "        steps.append(f\"   View returns: '{content}'\")\n"
                "        steps.append(f'5. RESPONSE MIDDLEWARE (reverse order):')\n"
                "        steps.append(f'   <- AuthenticationMiddleware')\n"
                "        steps.append(f'   <- CsrfViewMiddleware')\n"
                "        steps.append(f'   <- CommonMiddleware')\n"
                "        steps.append(f'   <- SessionMiddleware (saves session)')\n"
                "        steps.append(f'   <- SecurityMiddleware')\n"
                "        steps.append(f'6. HTTP RESPONSE: 200 OK')\n"
                "    else:\n"
                "        steps.append(f'3. URL RESOLVER: /{path}')\n"
                "        steps.append(f'   No pattern matched!')\n"
                "        steps.append(f'4. EXCEPTION: Resolver404 raised')\n"
                "        steps.append(f'5. ERROR HANDLER: handler404(request)')\n"
                "        steps.append(f'6. HTTP RESPONSE: 404 Not Found')\n\n"
                "    return steps\n\n"
                "# Try different URLs!\n"
                "test_urls = [\n"
                "    ('GET', ''),\n"
                "    ('GET', 'articles/5/'),\n"
                "    ('GET', 'users/django_fan/'),\n"
                "    ('GET', 'nonexistent/page/'),\n"
                "]\n\n"
                "for method, path in test_urls:\n"
                "    print('=' * 55)\n"
                "    steps = simulate_request(method, path)\n"
                "    for step in steps:\n"
                "        print(step)\n"
                "    print()"
            ),
        )

    # 5. Class-Based Views Overview (explanation)
    def _section_class_based_views_overview(self, module):
        return ModuleContent(
            module=module,
            title="Class-Based Views Overview",
            content_type="explanation",
            order=5,
            content=(
                "Class-based views (CBVs) let you structure your view logic as "
                "Python classes instead of functions. Each HTTP method (GET, POST, "
                "PUT, DELETE) maps to a separate class method, which keeps your "
                "code organized as views grow more complex.\n\n"
                "Why use CBVs?\n\n"
                "DRY (Don't Repeat Yourself) — CBVs let you share common logic "
                "through inheritance. For example, a base view can handle "
                "authentication while subclasses focus on specific pages.\n\n"
                "Mixins — Small, reusable classes that add specific behavior. "
                "You can combine LoginRequiredMixin, PermissionRequiredMixin, "
                "and your own mixins to build views with exactly the features "
                "you need.\n\n"
                "Generic views — Django ships with generic CBVs for the most "
                "common patterns: ListView, DetailView, CreateView, UpdateView, "
                "and DeleteView. These handle boilerplate so you can focus on "
                "what makes your view unique.\n\n"
                "When to use FBVs vs CBVs:\n\n"
                "Use FBVs when the view is simple, one-off, or when you want "
                "maximum clarity about what happens step by step.\n\n"
                "Use CBVs when you have repeated patterns, need to share logic "
                "across views, or want to leverage Django's generic views to "
                "avoid writing boilerplate."
            ),
        )

    # 6. Common View Patterns (code_example)
    def _section_common_view_patterns(self, module):
        return ModuleContent(
            module=module,
            title="Common View Patterns",
            content_type="code_example",
            order=6,
            content=(
                "Most web applications need the same five operations: list "
                "objects, show a single object, create, update, and delete. "
                "Below you can see each pattern implemented as both a "
                "function-based view and a class-based view.\n\n"
                "Notice how the CBV versions are shorter — Django's generic "
                "views handle the repetitive parts for you."
            ),
            code_snippet=(
                "from django.shortcuts import render, get_object_or_404, redirect\n"
                "from django.views.generic import (\n"
                "    ListView, DetailView, CreateView, UpdateView, DeleteView\n"
                ")\n"
                "from django.urls import reverse_lazy\n\n\n"
                "# ---- LIST VIEW ----\n\n"
                "# FBV\n"
                "def article_list(request):\n"
                "    articles = Article.objects.all()\n"
                "    return render(request, 'articles/list.html', {\n"
                "        'articles': articles,\n"
                "    })\n\n"
                "# CBV\n"
                "class ArticleListView(ListView):\n"
                "    model = Article\n"
                "    template_name = 'articles/list.html'\n"
                "    context_object_name = 'articles'\n\n\n"
                "# ---- DETAIL VIEW ----\n\n"
                "# FBV\n"
                "def article_detail(request, pk):\n"
                "    article = get_object_or_404(Article, pk=pk)\n"
                "    return render(request, 'articles/detail.html', {\n"
                "        'article': article,\n"
                "    })\n\n"
                "# CBV\n"
                "class ArticleDetailView(DetailView):\n"
                "    model = Article\n"
                "    template_name = 'articles/detail.html'\n\n\n"
                "# ---- CREATE VIEW ----\n\n"
                "# FBV\n"
                "def article_create(request):\n"
                "    if request.method == 'POST':\n"
                "        form = ArticleForm(request.POST)\n"
                "        if form.is_valid():\n"
                "            form.save()\n"
                "            return redirect('article-list')\n"
                "    else:\n"
                "        form = ArticleForm()\n"
                "    return render(request, 'articles/form.html', {'form': form})\n\n"
                "# CBV\n"
                "class ArticleCreateView(CreateView):\n"
                "    model = Article\n"
                "    fields = ['title', 'content', 'author']\n"
                "    template_name = 'articles/form.html'\n"
                "    success_url = reverse_lazy('article-list')\n\n\n"
                "# ---- UPDATE VIEW ----\n\n"
                "# FBV\n"
                "def article_update(request, pk):\n"
                "    article = get_object_or_404(Article, pk=pk)\n"
                "    if request.method == 'POST':\n"
                "        form = ArticleForm(request.POST, instance=article)\n"
                "        if form.is_valid():\n"
                "            form.save()\n"
                "            return redirect('article-detail', pk=pk)\n"
                "    else:\n"
                "        form = ArticleForm(instance=article)\n"
                "    return render(request, 'articles/form.html', {'form': form})\n\n"
                "# CBV\n"
                "class ArticleUpdateView(UpdateView):\n"
                "    model = Article\n"
                "    fields = ['title', 'content', 'author']\n"
                "    template_name = 'articles/form.html'\n\n\n"
                "# ---- DELETE VIEW ----\n\n"
                "# FBV\n"
                "def article_delete(request, pk):\n"
                "    article = get_object_or_404(Article, pk=pk)\n"
                "    if request.method == 'POST':\n"
                "        article.delete()\n"
                "        return redirect('article-list')\n"
                "    return render(request, 'articles/confirm_delete.html', {\n"
                "        'article': article,\n"
                "    })\n\n"
                "# CBV\n"
                "class ArticleDeleteView(DeleteView):\n"
                "    model = Article\n"
                "    template_name = 'articles/confirm_delete.html'\n"
                "    success_url = reverse_lazy('article-list')"
            ),
        )

    # 7. URL Configuration Best Practices (explanation)
    def _section_url_configuration_best_practices(self, module):
        return ModuleContent(
            module=module,
            title="URL Configuration Best Practices",
            content_type="explanation",
            order=7,
            content=(
                "Django's URL configuration is powerful and flexible. Here are "
                "the key concepts and best practices for organizing your URLs.\n\n"
                "App namespaces and include()\n"
                "Each Django app should have its own urls.py file. The root "
                "URL configuration uses include() to delegate to each app. "
                "This keeps your URL definitions modular and easy to maintain. "
                "Set app_name in each app's urls.py to create a namespace, "
                "which prevents name collisions between apps.\n\n"
                "Named URLs\n"
                "Always give your URL patterns a name argument. Named URLs let "
                "you reference routes by name instead of hard-coding paths. "
                "This means you can change a URL's path without updating every "
                "template and view that links to it.\n\n"
                "reverse() and reverse_lazy()\n"
                "Use reverse('app:name') in views and reverse_lazy('app:name') "
                "in class attributes to generate URLs from their names. In "
                "templates, use the {% url 'app:name' %} tag. This keeps your "
                "code decoupled from specific URL paths.\n\n"
                "URL parameters\n"
                "Django's path() function supports typed converters: "
                "<int:pk> matches integers, <str:name> matches non-empty "
                "strings, <slug:slug> matches slug strings, and <uuid:id> "
                "matches UUIDs. These converters validate the input and pass "
                "the captured value as a keyword argument to your view.\n\n"
                "Tips:\n"
                "• Keep URLs short, readable, and lowercase.\n"
                "• Use trailing slashes consistently (Django adds them by "
                "default via APPEND_SLASH).\n"
                "• Group related URLs under a common prefix using include().\n"
                "• Avoid deeply nested URLs — two or three levels is usually "
                "enough."
            ),
        )

    # ==================================================================
    # Templates and Static Files module
    # ==================================================================

    def _seed_templates_module(self):
        self.stdout.write("Seeding Templates and Static Files module...")

        # 1. Create or get the "Templates" category
        category, created = Category.objects.get_or_create(
            slug="templates",
            defaults={
                "name": "Templates",
                "icon": "layout",
                "description": (
                    "Learn how Django templates render dynamic HTML pages "
                    "and how static files bring styling and interactivity."
                ),
                "order": 3,
            },
        )
        status = "Created" if created else "Already exists"
        self.stdout.write(f"  Category 'Templates': {status}")

        # 2. Create or get the module
        module, created = Module.objects.get_or_create(
            slug="templates-and-static",
            defaults={
                "title": "Templates and Static Files",
                "description": (
                    "Learn how to render dynamic HTML with the Django template "
                    "language, use template inheritance to keep your markup DRY, "
                    "and manage static files like CSS, JavaScript, and images."
                ),
                "category": category,
                "difficulty": "beginner",
                "order": 3,
                "estimated_time": 40,
                "is_published": True,
            },
        )
        status = "Created" if created else "Already exists"
        self.stdout.write(f"  Module 'Templates and Static Files': {status}")

        # 3. Clear existing content so the command is re-runnable
        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        # 4. Build all content sections
        sections = self._build_templates_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_templates_sections(self, module):
        """Return a list of ModuleContent instances for the Templates module."""
        return [
            self._section_django_template_language(module),
            self._section_template_editor(module),
            self._section_template_inheritance(module),
            self._section_template_inheritance_diagram(module),
            self._section_static_files(module),
            self._section_filter_and_tag_reference(module),
        ]

    # 1. Django Template Language (explanation)
    def _section_django_template_language(self, module):
        return ModuleContent(
            module=module,
            title="Django Template Language",
            content_type="explanation",
            order=1,
            content=(
                "The Django Template Language (DTL) is a mini-language for "
                "producing dynamic HTML. It keeps presentation logic separate "
                "from your Python code, which makes templates easier to read "
                "and maintain.\n\n"
                "Variables — {{ variable }}\n"
                "Double curly braces output the value of a variable from the "
                "context dictionary your view passes to the template. You can "
                "use dot notation to access attributes, dictionary keys, list "
                "indices, and methods: {{ user.email }}, {{ items.0 }}.\n\n"
                "Tags — {% tag %}\n"
                "Tags provide logic like loops, conditionals, and template "
                "inheritance. They are wrapped in {% %} delimiters. Common "
                "tags include {% if %}, {% for %}, {% block %}, {% extends %}, "
                "{% include %}, {% url %}, and {% load %}.\n\n"
                "Filters — {{ value|filter }}\n"
                "Filters transform a variable before it is displayed. The pipe "
                "character separates the variable from the filter name. You can "
                "chain filters: {{ name|lower|truncatewords:5 }}. Common filters "
                "include date, default, length, upper, lower, and truncatewords.\n\n"
                "Comments — {# comment #}\n"
                "Single-line comments use {# #} and are stripped from the "
                "rendered output. For multi-line comments, use the "
                "{% comment %} ... {% endcomment %} tag.\n\n"
                "How Django finds templates\n"
                "Django looks for templates in two places. First, it checks the "
                "directories listed in the DIRS setting of the TEMPLATES "
                "configuration. Second, if APP_DIRS is True, it looks inside "
                "each installed app's templates/ subdirectory. The order matters "
                "— Django uses the first matching template it finds.\n\n"
                "Auto-escaping for security\n"
                "By default, Django auto-escapes all variable output in "
                "templates. Characters like <, >, &, and quotes are converted "
                "to their HTML entities, which prevents Cross-Site Scripting "
                "(XSS) attacks. If you trust the content and need raw HTML, "
                "use the |safe filter or the {% autoescape off %} tag — but "
                "do so carefully."
            ),
        )

    # 2. Template Editor (demo)
    def _section_template_editor(self, module):
        return ModuleContent(
            module=module,
            title="Template Editor",
            content_type="demo",
            order=2,
            content=(
                "Time to write your own templates! The editor below simulates "
                "a template engine in plain Python. It supports {{ variable }} "
                "substitution, dot notation for nested data, {% if %} "
                "conditionals, and {% for %} loops.\n\n"
                "Try changing the template string or the context data, then "
                "click Run to see the rendered output."
            ),
            code_snippet=(
                "# Django Template Editor Simulator\n"
                "# Write templates with {{ variables }} and see the rendered output!\n\n"
                "import re\n\n"
                "class SimpleTemplate:\n"
                "    def __init__(self, template_string):\n"
                "        self.template_string = template_string\n\n"
                "    def render(self, context):\n"
                "        result = self.template_string\n\n"
                "        # Handle {{ variable }} substitution\n"
                "        def replace_var(match):\n"
                "            var_name = match.group(1).strip()\n"
                "            # Support dot notation (e.g., user.name)\n"
                "            parts = var_name.split('.')\n"
                "            value = context\n"
                "            for part in parts:\n"
                "                if isinstance(value, dict):\n"
                "                    value = value.get(part, f'{{{{ {var_name} }}}}')\n"
                "                else:\n"
                "                    value = getattr(value, part, f'{{{{ {var_name} }}}}')\n"
                "            return str(value)\n\n"
                "        result = re.sub(r'\\{\\{(.+?)\\}\\}', replace_var, result)\n\n"
                "        # Handle {% if condition %} ... {% endif %}\n"
                "        def replace_if(match):\n"
                "            condition = match.group(1).strip()\n"
                "            content = match.group(2)\n"
                "            value = context.get(condition, False)\n"
                "            return content if value else ''\n\n"
                "        result = re.sub(\n"
                "            r'\\{%\\s*if\\s+(\\w+)\\s*%\\}(.*?)\\{%\\s*endif\\s*%\\}',\n"
                "            replace_if, result, flags=re.DOTALL\n"
                "        )\n\n"
                "        # Handle {% for item in list %} ... {% endfor %}\n"
                "        def replace_for(match):\n"
                "            var_name = match.group(1).strip()\n"
                "            list_name = match.group(2).strip()\n"
                "            body = match.group(3)\n"
                "            items = context.get(list_name, [])\n"
                "            output = []\n"
                "            for item in items:\n"
                "                loop_context = {**context, var_name: item}\n"
                "                rendered = re.sub(\n"
                "                    r'\\{\\{(.+?)\\}\\}',\n"
                "                    lambda m: str(loop_context.get(m.group(1).strip(), m.group(0))),\n"
                "                    body\n"
                "                )\n"
                "                output.append(rendered)\n"
                "            return ''.join(output)\n\n"
                "        result = re.sub(\n"
                "            r'\\{%\\s*for\\s+(\\w+)\\s+in\\s+(\\w+)\\s*%\\}(.*?)\\{%\\s*endfor\\s*%\\}',\n"
                "            replace_for, result, flags=re.DOTALL\n"
                "        )\n\n"
                "        return result\n\n"
                "# Define your template\n"
                "template = SimpleTemplate(\"\"\"\n"
                "<h1>{{ title }}</h1>\n"
                "<p>By {{ author }}</p>\n\n"
                "{% if show_tags %}\n"
                "<div class=\"tags\">\n"
                "  {% for tag in tags %}\n"
                "  <span class=\"tag\">{{ tag }}</span>\n"
                "  {% endfor %}\n"
                "</div>\n"
                "{% endif %}\n\n"
                "<ul>\n"
                "{% for item in items %}\n"
                "  <li>{{ item }}</li>\n"
                "{% endfor %}\n"
                "</ul>\n"
                "\"\"\")\n\n"
                "# Define your context data\n"
                "context = {\n"
                "    'title': 'Learning Django Templates',\n"
                "    'author': 'Django Developer',\n"
                "    'show_tags': True,\n"
                "    'tags': ['python', 'django', 'web'],\n"
                "    'items': ['Variables', 'Tags', 'Filters', 'Inheritance'],\n"
                "}\n\n"
                "# Render and display\n"
                "print(\"RENDERED OUTPUT:\")\n"
                "print(\"=\" * 40)\n"
                "print(template.render(context))"
            ),
        )

    # 3. Template Inheritance (explanation)
    def _section_template_inheritance(self, module):
        return ModuleContent(
            module=module,
            title="Template Inheritance",
            content_type="explanation",
            order=3,
            content=(
                "Template inheritance is one of Django's most powerful features. "
                "It lets you build a base skeleton template that contains the "
                "common elements of your site, then define blocks that child "
                "templates can override.\n\n"
                "How it works:\n\n"
                "1. Create a base template with {% block %} tags that mark "
                "sections child templates can replace. For example, "
                "{% block content %}Default content{% endblock %}.\n\n"
                "2. Create a child template that starts with "
                "{% extends 'base.html' %}. This tells Django to use the base "
                "template as the starting point.\n\n"
                "3. In the child template, override only the blocks you need. "
                "Any block you don't override keeps the default content from "
                "the parent.\n\n"
                "The three-level inheritance pattern\n\n"
                "Most Django projects use a three-level hierarchy:\n\n"
                "Level 1 — base.html: The site-wide skeleton with the HTML "
                "structure, navigation, footer, and CSS/JS includes. Defines "
                "broad blocks like title, content, sidebar, and extra_scripts.\n\n"
                "Level 2 — section layout (e.g., blog/base.html): Extends "
                "base.html and customizes the layout for a section of the site. "
                "For example, a blog layout might add a sidebar with categories "
                "and recent posts.\n\n"
                "Level 3 — page template (e.g., blog/post_detail.html): Extends "
                "the section layout and fills in the page-specific content.\n\n"
                "Tips:\n"
                "• Use {{ block.super }} inside a child block to include the "
                "parent's content instead of replacing it entirely.\n"
                "• Keep your base template lean — only put truly global elements "
                "there.\n"
                "• Name your blocks clearly: content, sidebar, title, extra_css, "
                "extra_js are common conventions."
            ),
        )

    # 4. Template Inheritance Diagram (demo)
    def _section_template_inheritance_diagram(self, module):
        return ModuleContent(
            module=module,
            title="Template Inheritance Diagram",
            content_type="demo",
            order=4,
            content=(
                "This interactive demo visualizes how template inheritance "
                "works. A base template defines blocks, a layout template "
                "overrides some of them, and a page template overrides more. "
                "The final output shows which template each block comes from.\n\n"
                "Try changing the block content or adding new blocks, then "
                "click Run to see the inheritance tree and resolved output."
            ),
            code_snippet=(
                "# Template Inheritance Visualizer\n"
                "# See how Django templates inherit and override blocks!\n\n"
                "class Template:\n"
                "    def __init__(self, name, parent=None, blocks=None):\n"
                "        self.name = name\n"
                "        self.parent = parent\n"
                "        self.blocks = blocks or {}\n\n"
                "    def resolve_block(self, block_name):\n"
                "        \"\"\"Find the final content for a block (child overrides parent).\"\"\"\n"
                "        if block_name in self.blocks:\n"
                "            return self.blocks[block_name], self.name\n"
                "        if self.parent:\n"
                "            return self.parent.resolve_block(block_name)\n"
                "        return f\"[empty: {block_name}]\", \"default\"\n\n"
                "# Define template hierarchy\n"
                "base = Template(\"base.html\", blocks={\n"
                "    \"title\": \"My Site\",\n"
                "    \"nav\": \"<nav>Home | About | Contact</nav>\",\n"
                "    \"content\": \"[No content yet]\",\n"
                "    \"sidebar\": \"<aside>Default sidebar</aside>\",\n"
                "    \"footer\": \"<footer>Copyright 2024</footer>\",\n"
                "})\n\n"
                "layout = Template(\"blog/layout.html\", parent=base, blocks={\n"
                "    \"title\": \"Blog - My Site\",\n"
                "    \"sidebar\": \"<aside>Blog categories | Recent posts</aside>\",\n"
                "})\n\n"
                "page = Template(\"blog/post_detail.html\", parent=layout, blocks={\n"
                "    \"title\": \"My First Post - Blog - My Site\",\n"
                "    \"content\": \"<article><h1>My First Post</h1><p>Hello world!</p></article>\",\n"
                "})\n\n"
                "# Visualize the inheritance chain\n"
                "templates = [base, layout, page]\n"
                "all_blocks = [\"title\", \"nav\", \"content\", \"sidebar\", \"footer\"]\n\n"
                "print(\"TEMPLATE INHERITANCE TREE\")\n"
                "print(\"=\" * 55)\n"
                "for i, t in enumerate(templates):\n"
                "    indent = \"  \" * i\n"
                "    arrow = \"extends -> \" if t.parent else \"\"\n"
                "    print(f\"{indent}{arrow}{t.name}\")\n"
                "    for block in all_blocks:\n"
                "        if block in t.blocks:\n"
                "            preview = t.blocks[block][:40]\n"
                "            print(f\"{indent}  [block {block}] = \\\"{preview}\\\"\")\n\n"
                "print(\"\\n\\nFINAL RESOLVED BLOCKS (for post_detail.html)\")\n"
                "print(\"=\" * 55)\n"
                "for block in all_blocks:\n"
                "    content, source = page.resolve_block(block)\n"
                "    marker = \" (overridden)\" if source != \"base.html\" else \" (inherited)\"\n"
                "    print(f\"  {block:<12} from {source:<25}{marker}\")\n"
                "    print(f\"              -> {content[:50]}\")"
            ),
        )

    # 5. Static Files (explanation)
    def _section_static_files(self, module):
        return ModuleContent(
            module=module,
            title="Static Files",
            content_type="explanation",
            order=5,
            content=(
                "Static files are the CSS, JavaScript, and images that make "
                "your site look and feel polished. Django provides a built-in "
                "framework for managing them across development and production.\n\n"
                "Key settings:\n\n"
                "STATIC_URL — The URL prefix for static files, typically "
                "'/static/'. This is what appears in your HTML src and href "
                "attributes.\n\n"
                "STATICFILES_DIRS — A list of additional directories where "
                "Django looks for static files beyond each app's static/ "
                "folder. Useful for project-wide assets like a global CSS "
                "file or shared JavaScript.\n\n"
                "STATIC_ROOT — The directory where collectstatic gathers all "
                "static files for production deployment. You should never "
                "put files here manually.\n\n"
                "Using static files in templates:\n\n"
                "1. Load the static tag library at the top of your template: "
                "{% load static %}\n\n"
                "2. Reference files with the {% static %} tag:\n"
                "   <link rel=\"stylesheet\" href=\"{% static 'css/style.css' %}\">\n"
                "   <script src=\"{% static 'js/app.js' %}\"></script>\n"
                "   <img src=\"{% static 'images/logo.png' %}\" alt=\"Logo\">\n\n"
                "The {% static %} tag generates the correct URL regardless of "
                "your STATIC_URL setting, which is important when you move to "
                "production and serve files from a CDN or different domain.\n\n"
                "collectstatic for production:\n\n"
                "In development, Django serves static files automatically. In "
                "production, you run python manage.py collectstatic to copy "
                "all static files into STATIC_ROOT. From there, a web server "
                "like Nginx or a CDN serves them efficiently. This separation "
                "keeps Django focused on dynamic content while static assets "
                "are served by tools optimized for that job."
            ),
        )

    # 6. Template Filters and Tags Reference (code_example)
    def _section_filter_and_tag_reference(self, module):
        return ModuleContent(
            module=module,
            title="Template Filters and Tags Reference",
            content_type="code_example",
            order=6,
            content=(
                "Django ships with dozens of built-in template filters and "
                "tags. Below is a reference of the ones you will use most "
                "often.\n\n"
                "Filters transform a value before display. They are applied "
                "with the pipe character: {{ value|filter_name }}. Some "
                "filters accept an argument after a colon: "
                "{{ value|truncatewords:10 }}.\n\n"
                "Common filters:\n"
                "• date — Formats a date (e.g., {{ post.date|date:'M d, Y' }})\n"
                "• default — Provides a fallback if the value is falsy\n"
                "• length — Returns the length of a string or list\n"
                "• truncatewords — Truncates text after N words\n"
                "• upper / lower — Converts text to uppercase or lowercase\n"
                "• join — Joins a list with a separator string\n"
                "• safe — Marks a string as safe HTML (disables auto-escaping)\n"
                "• escape — Forces HTML escaping on a value\n"
                "• linebreaks — Converts newlines to <p> and <br> tags\n"
                "• slugify — Converts text to a URL-friendly slug\n"
                "• dictsort — Sorts a list of dicts by a given key\n"
                "• floatformat — Rounds a float to N decimal places\n\n"
                "Common tags:\n"
                "• {% if %} / {% elif %} / {% else %} — Conditional logic\n"
                "• {% for %} / {% empty %} — Loop with optional empty fallback\n"
                "• {% block %} / {% endblock %} — Define overridable sections\n"
                "• {% extends %} — Inherit from a parent template\n"
                "• {% include %} — Include another template inline\n"
                "• {% url 'name' %} — Reverse a named URL pattern\n"
                "• {% static 'path' %} — Generate a static file URL\n"
                "• {% csrf_token %} — Insert a CSRF hidden input for forms\n"
                "• {% with %} — Assign a value to a temporary variable\n"
                "• {% load %} — Load a custom template tag library\n\n"
                "The code snippet below shows practical examples of each."
            ),
            code_snippet=(
                "{# ── FILTERS ── #}\n\n"
                "{# date: format a datetime #}\n"
                "{{ post.published_at|date:'F j, Y' }}\n"
                "{# Output: January 15, 2024 #}\n\n"
                "{# default: fallback for empty values #}\n"
                "{{ user.nickname|default:'Anonymous' }}\n\n"
                "{# length: count items #}\n"
                "{{ comments|length }} comments\n\n"
                "{# truncatewords: shorten text #}\n"
                "{{ article.body|truncatewords:20 }}\n\n"
                "{# upper / lower: change case #}\n"
                "{{ name|upper }}   {# ALICE #}\n"
                "{{ name|lower }}   {# alice #}\n\n"
                "{# join: combine a list into a string #}\n"
                "{{ tags|join:', ' }}\n"
                "{# Output: python, django, web #}\n\n"
                "{# safe: mark trusted HTML #}\n"
                "{{ article.html_body|safe }}\n\n"
                "{# escape: force escaping #}\n"
                "{{ user_input|escape }}\n\n"
                "{# linebreaks: newlines to <p>/<br> #}\n"
                "{{ post.content|linebreaks }}\n\n"
                "{# slugify: URL-friendly text #}\n"
                "{{ title|slugify }}\n"
                "{# 'My First Post' -> 'my-first-post' #}\n\n"
                "{# floatformat: round decimals #}\n"
                "{{ price|floatformat:2 }}\n"
                "{# 19.5 -> 19.50 #}\n\n\n"
                "{# ── TAGS ── #}\n\n"
                "{# if / elif / else #}\n"
                "{% if user.is_authenticated %}\n"
                "  <p>Welcome, {{ user.username }}!</p>\n"
                "{% elif user.is_anonymous %}\n"
                "  <p>Please log in.</p>\n"
                "{% else %}\n"
                "  <p>Hello, guest.</p>\n"
                "{% endif %}\n\n"
                "{# for loop with empty fallback #}\n"
                "{% for article in articles %}\n"
                "  <h2>{{ article.title }}</h2>\n"
                "{% empty %}\n"
                "  <p>No articles yet.</p>\n"
                "{% endfor %}\n\n"
                "{# block / extends — template inheritance #}\n"
                "{% extends 'base.html' %}\n"
                "{% block content %}\n"
                "  <h1>My Page</h1>\n"
                "{% endblock %}\n\n"
                "{# include — reuse a partial template #}\n"
                "{% include 'components/card.html' with title=article.title %}\n\n"
                "{# url — reverse a named URL #}\n"
                "<a href=\"{% url 'article-detail' pk=article.pk %}\">Read more</a>\n\n"
                "{# static — reference a static file #}\n"
                "{% load static %}\n"
                "<link rel=\"stylesheet\" href=\"{% static 'css/style.css' %}\">\n\n"
                "{# csrf_token — required in every POST form #}\n"
                "<form method=\"post\">\n"
                "  {% csrf_token %}\n"
                "  <button type=\"submit\">Submit</button>\n"
                "</form>\n\n"
                "{# with — create a temporary variable #}\n"
                "{% with total=articles|length %}\n"
                "  <p>{{ total }} article{{ total|pluralize }}.</p>\n"
                "{% endwith %}\n\n"
                "{# load — import a tag library #}\n"
                "{% load humanize %}\n"
                "{{ large_number|intcomma }}\n"
                "{# 1000000 -> 1,000,000 #}"
            ),
        )

    # ==================================================================
    # Admin Interface module
    # ==================================================================

    def _seed_admin_module(self):
        self.stdout.write("Seeding Admin Interface module...")

        # 1. Create or get the "Admin" category
        category, created = Category.objects.get_or_create(
            slug="admin",
            defaults={
                "name": "Admin",
                "icon": "settings",
                "description": (
                    "Learn how to use and customise Django's built-in admin "
                    "interface to manage your application data."
                ),
                "order": 4,
            },
        )
        status = "Created" if created else "Already exists"
        self.stdout.write(f"  Category 'Admin': {status}")

        # 2. Create or get the module
        module, created = Module.objects.get_or_create(
            slug="admin-interface",
            defaults={
                "title": "Admin Interface",
                "description": (
                    "Learn how to use Django's powerful built-in admin interface "
                    "to manage your data. Explore admin registration, "
                    "customisation options, inline editing, and custom actions."
                ),
                "category": category,
                "difficulty": "beginner",
                "order": 4,
                "estimated_time": 35,
                "is_published": True,
            },
        )
        status = "Created" if created else "Already exists"
        self.stdout.write(f"  Module 'Admin Interface': {status}")

        # 3. Set prerequisites to the Models module
        prereq = Module.objects.filter(slug="models-and-migrations").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Models and Migrations")

        # 4. Clear existing content so the command is re-runnable
        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        # 5. Build all content sections
        sections = self._build_admin_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_admin_sections(self, module):
        """Return a list of ModuleContent instances for the Admin module."""
        return [
            self._section_what_is_admin(module),
            self._section_admin_demo(module),
            self._section_admin_config_options(module),
            self._section_inline_editing(module),
            self._section_inline_editing_examples(module),
            self._section_custom_admin_actions(module),
            self._section_admin_best_practices(module),
        ]

    # 1. What is the Django Admin? (explanation)
    def _section_what_is_admin(self, module):
        return ModuleContent(
            module=module,
            title="What is the Django Admin?",
            content_type="explanation",
            order=1,
            content=(
                "Django ships with a built-in admin interface that automatically "
                "generates CRUD (Create, Read, Update, Delete) pages for your "
                "models. With just a few lines of code you get a fully functional "
                "web interface for managing your application data.\n\n"
                "How to enable the admin for a model:\n\n"
                "1. Register your model with admin.site.register(MyModel) in your "
                "app's admin.py file.\n"
                "2. Create a superuser account by running "
                "python manage.py createsuperuser.\n"
                "3. Start the development server and navigate to /admin/ in your "
                "browser.\n\n"
                "Once registered, the admin gives you:\n\n"
                "• A list view showing all objects with sorting and filtering\n"
                "• A detail/edit form for each object\n"
                "• The ability to create new objects\n"
                "• Bulk delete and custom actions\n"
                "• Search across fields you specify\n\n"
                "The admin is designed for internal use by trusted staff — it is "
                "not meant to be exposed to end users. Think of it as a power "
                "tool for site administrators and content managers.\n\n"
                "You can customise almost every aspect of the admin by creating "
                "a ModelAdmin class and passing it to admin.site.register, or by "
                "using the @admin.register decorator."
            ),
        )

    # 2. Admin Demo (demo)
    def _section_admin_demo(self, module):
        return ModuleContent(
            module=module,
            title="Admin Demo",
            content_type="demo",
            order=2,
            content=(
                "This interactive demo simulates Django's admin registration "
                "and configuration. Since we cannot run the real admin in a "
                "sandbox, we simulate it by defining models and admin classes, "
                "then printing what the admin interface would display.\n\n"
                "Try modifying the ArticleAdmin or CommentAdmin classes — "
                "change list_display, add filters, or register new models."
            ),
            code_snippet=(
                "# Django Admin Simulator\n"
                "# See how admin configuration affects the admin interface!\n\n"
                "class AdminSite:\n"
                "    def __init__(self):\n"
                "        self.registry = {}\n\n"
                "    def register(self, model_class, admin_class=None):\n"
                "        admin_class = admin_class or ModelAdmin\n"
                "        self.registry[model_class.__name__] = admin_class(model_class)\n\n"
                "    def display(self):\n"
                "        for model_name, admin in self.registry.items():\n"
                "            print(f\"\\n{'=' * 55}\")\n"
                "            print(f\"  ADMIN: {model_name}\")\n"
                "            print(f\"{'=' * 55}\")\n"
                "            print(f\"  List Display:  {admin.list_display}\")\n"
                "            print(f\"  List Filter:   {admin.list_filter}\")\n"
                "            print(f\"  Search Fields: {admin.search_fields}\")\n"
                "            if admin.readonly_fields:\n"
                "                print(f\"  Read-only:     {admin.readonly_fields}\")\n"
                "            if admin.actions:\n"
                "                print(f\"  Actions:       {admin.actions}\")\n\n"
                "            # Simulate list view\n"
                "            print(f\"\\n  {'\\u2500' * 50}\")\n"
                "            headers = admin.list_display\n"
                "            print(f\"  | {'  | '.join(h.upper()[:12].ljust(12) for h in headers)} |\")\n"
                "            print(f\"  {'\\u2500' * 50}\")\n"
                "            for obj in admin.get_sample_data():\n"
                "                row = []\n"
                "                for field in headers:\n"
                "                    val = str(obj.get(field, ''))[:12].ljust(12)\n"
                "                    row.append(val)\n"
                "                print(f\"  | {'  | '.join(row)} |\")\n"
                "            print(f\"  {'\\u2500' * 50}\")\n\n"
                "class ModelAdmin:\n"
                "    list_display = ('__str__',)\n"
                "    list_filter = ()\n"
                "    search_fields = ()\n"
                "    readonly_fields = ()\n"
                "    actions = ()\n\n"
                "    def __init__(self, model_class):\n"
                "        self.model = model_class\n\n"
                "    def get_sample_data(self):\n"
                "        return self.model.sample_data()\n\n"
                "# Define your models\n"
                "class Article:\n"
                "    @staticmethod\n"
                "    def sample_data():\n"
                "        return [\n"
                "            {'id': 1, 'title': 'Django Intro', 'status': 'published', 'author': 'Alice', 'views': 142},\n"
                "            {'id': 2, 'title': 'ORM Deep Dive', 'status': 'draft', 'author': 'Bob', 'views': 0},\n"
                "            {'id': 3, 'title': 'Admin Tips', 'status': 'published', 'author': 'Alice', 'views': 89},\n"
                "        ]\n\n"
                "class Comment:\n"
                "    @staticmethod\n"
                "    def sample_data():\n"
                "        return [\n"
                "            {'id': 1, 'article': 'Django Intro', 'author': 'Charlie', 'approved': True},\n"
                "            {'id': 2, 'article': 'Django Intro', 'author': 'Dana', 'approved': False},\n"
                "        ]\n\n"
                "# Configure admin classes\n"
                "class ArticleAdmin(ModelAdmin):\n"
                "    list_display = ('id', 'title', 'status', 'author', 'views')\n"
                "    list_filter = ('status', 'author')\n"
                "    search_fields = ('title', 'author')\n"
                "    actions = ('publish_selected', 'unpublish_selected')\n\n"
                "class CommentAdmin(ModelAdmin):\n"
                "    list_display = ('id', 'article', 'author', 'approved')\n"
                "    list_filter = ('approved',)\n"
                "    readonly_fields = ('article', 'author')\n\n"
                "# Register and display\n"
                "site = AdminSite()\n"
                "site.register(Article, ArticleAdmin)\n"
                "site.register(Comment, CommentAdmin)\n"
                "site.display()"
            ),
        )

    # 3. Admin Configuration Options (code_example)
    def _section_admin_config_options(self, module):
        return ModuleContent(
            module=module,
            title="Admin Configuration Options",
            content_type="code_example",
            order=3,
            content=(
                "Django's ModelAdmin class provides many options to customise "
                "how your models appear in the admin. Here are the most "
                "important ones:\n\n"
                "list_display — columns shown in the list view\n"
                "list_filter — sidebar filters for narrowing results\n"
                "search_fields — fields included in the search box\n"
                "list_editable — fields editable directly in the list view\n"
                "readonly_fields — fields that cannot be edited\n"
                "prepopulated_fields — auto-fill fields (e.g. slug from title)\n"
                "ordering — default sort order\n"
                "list_per_page — number of items per page\n"
                "fieldsets — group and organise fields on the edit form\n"
                "filter_horizontal — widget for ManyToMany fields\n\n"
                "The code snippet below shows all of these in action."
            ),
            code_snippet=(
                "from django.contrib import admin\n"
                "from .models import Article, Tag\n\n\n"
                "@admin.register(Article)\n"
                "class ArticleAdmin(admin.ModelAdmin):\n"
                "    # Columns shown in the list view\n"
                "    list_display = (\n"
                "        'title', 'author', 'status',\n"
                "        'published_date', 'view_count',\n"
                "    )\n\n"
                "    # Sidebar filters\n"
                "    list_filter = ('status', 'author', 'published_date')\n\n"
                "    # Search box searches these fields\n"
                "    search_fields = ('title', 'content', 'author__username')\n\n"
                "    # Editable directly in the list view\n"
                "    list_editable = ('status',)\n\n"
                "    # Fields that cannot be changed\n"
                "    readonly_fields = ('view_count', 'created_at', 'updated_at')\n\n"
                "    # Auto-populate slug from title\n"
                "    prepopulated_fields = {'slug': ('title',)}\n\n"
                "    # Default sort order\n"
                "    ordering = ('-published_date',)\n\n"
                "    # Items per page in the list view\n"
                "    list_per_page = 25\n\n"
                "    # Organise the edit form into sections\n"
                "    fieldsets = (\n"
                "        (None, {\n"
                "            'fields': ('title', 'slug', 'author'),\n"
                "        }),\n"
                "        ('Content', {\n"
                "            'fields': ('content', 'excerpt'),\n"
                "            'classes': ('wide',),\n"
                "        }),\n"
                "        ('Publishing', {\n"
                "            'fields': ('status', 'published_date', 'tags'),\n"
                "        }),\n"
                "        ('Metadata', {\n"
                "            'fields': ('view_count', 'created_at', 'updated_at'),\n"
                "            'classes': ('collapse',),\n"
                "        }),\n"
                "    )\n\n"
                "    # Nice widget for ManyToMany fields\n"
                "    filter_horizontal = ('tags',)"
            ),
        )

    # 4. Inline Editing (explanation)
    def _section_inline_editing(self, module):
        return ModuleContent(
            module=module,
            title="Inline Editing",
            content_type="explanation",
            order=4,
            content=(
                "Inline editing lets you edit related objects on the same page "
                "as the parent object. Instead of navigating to a separate form "
                "for each child record, you see them all together.\n\n"
                "Django provides two inline classes:\n\n"
                "TabularInline — displays related objects in a compact table "
                "layout. Each row is one related object with fields as columns. "
                "Best for models with a small number of fields.\n\n"
                "StackedInline — displays each related object as a stacked form, "
                "similar to the regular edit form. Each field gets its own row. "
                "Best for models with many fields or when you need more space.\n\n"
                "Common use cases:\n\n"
                "• Editing order items on the order page\n"
                "• Managing images attached to a product\n"
                "• Adding answers to a quiz question\n"
                "• Editing address records for a customer\n\n"
                "To use inlines, create an inline class that inherits from "
                "TabularInline or StackedInline, set the model attribute to the "
                "related model, then add it to the parent ModelAdmin's inlines "
                "list."
            ),
        )

    # 5. Inline Editing Examples (code_example)
    def _section_inline_editing_examples(self, module):
        return ModuleContent(
            module=module,
            title="Inline Editing Examples",
            content_type="code_example",
            order=5,
            content=(
                "Below are examples of both TabularInline and StackedInline "
                "with a parent/child model relationship. The Order model has "
                "many OrderItem children, and the BlogPost model has many "
                "Comment children."
            ),
            code_snippet=(
                "from django.contrib import admin\n"
                "from .models import Order, OrderItem, BlogPost, Comment\n\n\n"
                "# --- TabularInline: compact table layout ---\n\n"
                "class OrderItemInline(admin.TabularInline):\n"
                "    model = OrderItem\n"
                "    extra = 1  # Number of empty forms to show\n"
                "    fields = ('product', 'quantity', 'unit_price', 'subtotal')\n"
                "    readonly_fields = ('subtotal',)\n\n\n"
                "@admin.register(Order)\n"
                "class OrderAdmin(admin.ModelAdmin):\n"
                "    list_display = ('id', 'customer', 'status', 'total', 'created_at')\n"
                "    list_filter = ('status',)\n"
                "    inlines = [OrderItemInline]\n\n\n"
                "# --- StackedInline: full-width stacked layout ---\n\n"
                "class CommentInline(admin.StackedInline):\n"
                "    model = Comment\n"
                "    extra = 0  # Don't show empty forms\n"
                "    fields = ('author', 'body', 'is_approved')\n"
                "    readonly_fields = ('author',)\n\n\n"
                "@admin.register(BlogPost)\n"
                "class BlogPostAdmin(admin.ModelAdmin):\n"
                "    list_display = ('title', 'author', 'published', 'comment_count')\n"
                "    inlines = [CommentInline]\n\n"
                "    @admin.display(description='Comments')\n"
                "    def comment_count(self, obj):\n"
                "        return obj.comments.count()"
            ),
        )

    # 6. Custom Admin Actions (demo)
    def _section_custom_admin_actions(self, module):
        return ModuleContent(
            module=module,
            title="Custom Admin Actions",
            content_type="demo",
            order=6,
            content=(
                "Custom admin actions let you perform bulk operations on "
                "selected objects in the list view. This demo simulates "
                "defining actions and applying them to sample data.\n\n"
                "Try modifying the actions or adding your own, then click "
                "Run to see the results."
            ),
            code_snippet=(
                "# Custom Admin Actions Simulator\n"
                "# Define actions and see them applied to your data!\n\n"
                "class QuerySet:\n"
                "    def __init__(self, data):\n"
                "        self.data = data\n\n"
                "    def update(self, **kwargs):\n"
                "        count = 0\n"
                "        for item in self.data:\n"
                "            for key, value in kwargs.items():\n"
                "                item[key] = value\n"
                "                count += 1\n"
                "        return count\n\n"
                "    def __iter__(self):\n"
                "        return iter(self.data)\n\n"
                "    def __len__(self):\n"
                "        return len(self.data)\n\n"
                "# Sample articles\n"
                "articles = [\n"
                "    {'id': 1, 'title': 'Getting Started', 'status': 'draft', 'featured': False},\n"
                "    {'id': 2, 'title': 'Advanced Django', 'status': 'draft', 'featured': False},\n"
                "    {'id': 3, 'title': 'REST APIs', 'status': 'published', 'featured': True},\n"
                "    {'id': 4, 'title': 'Testing Guide', 'status': 'draft', 'featured': False},\n"
                "]\n\n"
                "def show_articles(label):\n"
                "    print(f\"\\n{label}\")\n"
                "    print(\"-\" * 55)\n"
                "    print(f\"  {'ID':<4} {'TITLE':<20} {'STATUS':<12} {'FEATURED':<10}\")\n"
                "    print(f\"  {'\\u2500'*4} {'\\u2500'*20} {'\\u2500'*12} {'\\u2500'*10}\")\n"
                "    for a in articles:\n"
                "        feat = 'Yes' if a['featured'] else 'No'\n"
                "        print(f\"  {a['id']:<4} {a['title']:<20} {a['status']:<12} {feat:<10}\")\n\n"
                "# Define custom actions\n"
                "def publish_selected(queryset):\n"
                '    """Publish all selected articles."""\n'
                "    count = queryset.update(status='published')\n"
                "    print(f\"  Action: Published {count} article(s)\")\n\n"
                "def make_featured(queryset):\n"
                '    """Mark selected articles as featured."""\n'
                "    count = queryset.update(featured=True)\n"
                "    print(f\"  Action: Marked {count} article(s) as featured\")\n\n"
                "def reset_to_draft(queryset):\n"
                '    """Reset selected articles to draft status."""\n'
                "    count = queryset.update(status='draft', featured=False)\n"
                "    print(f\"  Action: Reset {count} article(s) to draft\")\n\n"
                "# Show initial state\n"
                "show_articles(\"BEFORE ACTIONS:\")\n\n"
                "# Apply actions to draft articles\n"
                "print(\"\\n\\nApplying 'publish_selected' to draft articles...\")\n"
                "draft_articles = QuerySet([a for a in articles if a['status'] == 'draft'])\n"
                "publish_selected(draft_articles)\n\n"
                "show_articles(\"AFTER PUBLISH:\")\n\n"
                "# Apply featured action\n"
                "print(\"\\nApplying 'make_featured' to first two articles...\")\n"
                "selected = QuerySet(articles[:2])\n"
                "make_featured(selected)\n\n"
                "show_articles(\"AFTER FEATURED:\")"
            ),
        )

    # 7. Admin Best Practices (explanation)
    def _section_admin_best_practices(self, module):
        return ModuleContent(
            module=module,
            title="Admin Best Practices",
            content_type="explanation",
            order=7,
            content=(
                "Here are some tips for getting the most out of the Django "
                "admin:\n\n"
                "Use list_display for quick scanning — add the most important "
                "fields so you can see key information at a glance without "
                "opening each record.\n\n"
                "Add search_fields for large datasets — when you have hundreds "
                "or thousands of records, a search box saves a lot of time. "
                "Include the fields users are most likely to search by.\n\n"
                "Use readonly_fields for computed or sensitive data — prevent "
                "accidental edits to fields like timestamps, calculated totals, "
                "or imported data that should not be changed manually.\n\n"
                "Create custom actions for bulk operations — instead of editing "
                "records one by one, define actions like 'Publish selected' or "
                "'Export to CSV' that work on multiple objects at once.\n\n"
                "Use fieldsets to organise the edit form — group related fields "
                "together and use the collapse class to hide less-used sections. "
                "This makes the form easier to navigate.\n\n"
                "Do not expose the admin to end users — the admin is a power "
                "tool for trusted staff. Build a separate frontend for your "
                "public-facing application. The admin has no rate limiting, "
                "no fine-grained permissions UI, and assumes the user is "
                "trusted."
            ),
        )
