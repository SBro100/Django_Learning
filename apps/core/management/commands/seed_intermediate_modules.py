"""
Management command to seed intermediate modules with educational content,
interactive demos, and reference material.
"""

from django.core.management.base import BaseCommand

from apps.core.models import Category, Module, ModuleContent


class Command(BaseCommand):
    help = "Seed intermediate modules with content."

    def handle(self, *args, **options):
        self._seed_forms_module()
        self._seed_auth_module()
        self._seed_cbv_module()
        self._seed_api_module()
        self._seed_middleware_module()
        self.stdout.write(self.style.SUCCESS("\nAll intermediate modules seeded!"))

    # ==================================================================
    # Forms and Validation module (6.1)
    # ==================================================================

    def _seed_forms_module(self):
        self.stdout.write("Seeding Forms and Validation module...")

        category, created = Category.objects.get_or_create(
            slug="forms",
            defaults={
                "name": "Forms",
                "icon": "document-text",
                "description": "Learn how Django forms handle user input, validation, and security.",
                "order": 5,
            },
        )
        self.stdout.write(
            f"  Category 'Forms': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="forms-and-validation",
            defaults={
                "title": "Forms and Validation",
                "description": (
                    "Learn how to handle user input with Django forms, "
                    "implement client-side and server-side validation, "
                    "create custom validators, and protect your forms with CSRF tokens."
                ),
                "category": category,
                "difficulty": "intermediate",
                "order": 1,
                "estimated_time": 50,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Forms and Validation': {'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="views-and-urls").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Views and URL Patterns")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_forms_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_forms_sections(self, module):
        return [
            self._forms_what_are_forms(module),
            self._forms_basic_form_example(module),
            self._forms_form_builder_demo(module),
            self._forms_modelforms(module),
            self._forms_validation_demo(module),
            self._forms_builtin_validators(module),
            self._forms_custom_validators(module),
            self._forms_csrf_protection(module),
        ]

    # ------------------------------------------------------------------
    # 1. What are Django Forms? (explanation)
    # ------------------------------------------------------------------

    def _forms_what_are_forms(self, module):
        return ModuleContent(
            module=module,
            title="What are Django Forms?",
            content_type="explanation",
            order=1,
            content=(
                "Django forms are Python classes that handle the complete lifecycle "
                "of user input: rendering HTML form fields, validating submitted "
                "data, and converting that data into Python objects.\n\n"
                "Django provides three main form types:\n\n"
                "Form \u2014 The base class for building forms from scratch. You define "
                "each field explicitly, giving you full control over what data the "
                "form accepts.\n\n"
                "ModelForm \u2014 A form that is automatically generated from a Django "
                "model. It reads the model\u2019s fields and creates matching form "
                "fields, saving you from duplicating field definitions.\n\n"
                "Formsets \u2014 A layer on top of forms that lets you handle multiple "
                "instances of the same form on a single page. For example, you "
                "might use a formset to let a user add several phone numbers at "
                "once.\n\n"
                "The typical form workflow is:\n"
                "1. Define a form class with the fields you need.\n"
                "2. In your view, instantiate the form (empty for GET, with data for POST).\n"
                "3. Call form.is_valid() to trigger validation.\n"
                "4. If valid, access cleaned data via form.cleaned_data.\n"
                "5. If invalid, re-render the form \u2014 Django attaches error messages "
                "automatically.\n\n"
                "Forms also handle rendering. You can output the entire form as "
                "HTML with form.as_p(), form.as_table(), or form.as_div(). Each "
                "field knows how to render itself as the appropriate HTML input "
                "element, and Django automatically includes id and name attributes "
                "so the data maps back to the right field on submission."
            ),
        )

    # ------------------------------------------------------------------
    # 2. Basic Form Example (code_example)
    # ------------------------------------------------------------------

    def _forms_basic_form_example(self, module):
        return ModuleContent(
            module=module,
            title="Basic Form Example",
            content_type="code_example",
            order=2,
            content=(
                "Below is a simple ContactForm that demonstrates the most common "
                "form fields and widgets. Notice how CharField maps to a text "
                "input, EmailField adds email validation, and the Textarea widget "
                "turns a CharField into a multi-line text area.\n\n"
                "The second block shows how to use this form in a view. On GET "
                "requests the view creates an empty form. On POST it binds the "
                "submitted data, validates it, and either processes the clean data "
                "or re-renders the form with errors."
            ),
            code_snippet=(
                "from django import forms\n\n\n"
                "class ContactForm(forms.Form):\n"
                "    name = forms.CharField(\n"
                "        max_length=100,\n"
                "        widget=forms.TextInput(attrs={'placeholder': 'Your name'})\n"
                "    )\n"
                "    email = forms.EmailField()\n"
                "    subject = forms.CharField(max_length=200)\n"
                "    message = forms.CharField(\n"
                "        widget=forms.Textarea(attrs={'rows': 5, 'cols': 40})\n"
                "    )\n\n\n"
                "# Using the form in a view\n"
                "from django.shortcuts import render, redirect\n\n\n"
                "def contact_view(request):\n"
                "    if request.method == 'POST':\n"
                "        form = ContactForm(request.POST)\n"
                "        if form.is_valid():\n"
                "            # Access validated data\n"
                "            name = form.cleaned_data['name']\n"
                "            email = form.cleaned_data['email']\n"
                "            message = form.cleaned_data['message']\n"
                "            # ... send email, save to DB, etc.\n"
                "            return redirect('contact-success')\n"
                "    else:\n"
                "        form = ContactForm()\n"
                "    return render(request, 'contact.html', {'form': form})"
            ),
        )

    # ------------------------------------------------------------------
    # 3. Form Builder (demo)
    # ------------------------------------------------------------------

    def _forms_form_builder_demo(self, module):
        return ModuleContent(
            module=module,
            title="Form Builder",
            content_type="demo",
            order=3,
            content=(
                "Build your own Django-style form! This interactive demo "
                "simulates how Django forms render HTML and handle field "
                "definitions. Add fields, change their types, and see the "
                "generated form class code and rendered HTML output.\n\n"
                "Try modifying the form definition and click Run to see "
                "the results."
            ),
            code_snippet=(
                "# Interactive Form Builder\n"
                "# Simulates Django form rendering in plain Python\n\n"
                "class Widget:\n"
                "    def __init__(self, widget_type='text', attrs=None):\n"
                "        self.widget_type = widget_type\n"
                "        self.attrs = attrs or {}\n\n"
                "    def render(self, name, value=''):\n"
                "        attr_str = ' '.join(f'{k}=\"{v}\"' for k, v in self.attrs.items()\n"
                "                            if k != 'choices')\n"
                "        if self.widget_type == 'textarea':\n"
                "            return f'<textarea name=\"{name}\" {attr_str}>{value}</textarea>'\n"
                "        if self.widget_type == 'select':\n"
                "            options = ''.join(\n"
                "                f'<option value=\"{v}\">{label}</option>'\n"
                "                for v, label in self.attrs.get('choices', [])\n"
                "            )\n"
                "            return f'<select name=\"{name}\">{options}</select>'\n"
                "        if self.widget_type == 'checkbox':\n"
                "            return f'<input type=\"checkbox\" name=\"{name}\" {attr_str}>'\n"
                "        return f'<input type=\"{self.widget_type}\" name=\"{name}\" {attr_str}>'\n\n"
                "class FormField:\n"
                "    def __init__(self, field_type, label, widget=None, required=True, **kwargs):\n"
                "        self.field_type = field_type\n"
                "        self.label = label\n"
                "        self.widget = widget or Widget()\n"
                "        self.required = required\n"
                "        self.kwargs = kwargs\n\n"
                "class Form:\n"
                "    def __init__(self, name='MyForm'):\n"
                "        self.name = name\n"
                "        self.fields = {}\n\n"
                "    def add_field(self, name, field):\n"
                "        self.fields[name] = field\n\n"
                "    def generate_class_code(self):\n"
                "        lines = [f'class {self.name}(forms.Form):']\n"
                "        for name, field in self.fields.items():\n"
                "            params = []\n"
                "            if not field.required:\n"
                "                params.append('required=False')\n"
                "            for k, v in field.kwargs.items():\n"
                "                params.append(f'{k}={v!r}')\n"
                "            param_str = ', '.join(params)\n"
                "            if param_str:\n"
                "                lines.append(f'    {name} = forms.{field.field_type}({param_str})')\n"
                "            else:\n"
                "                lines.append(f'    {name} = forms.{field.field_type}()')\n"
                "        return '\\n'.join(lines)\n\n"
                "    def render_html(self):\n"
                "        html = ['<form method=\"post\">']\n"
                "        html.append('  <input type=\"hidden\" name=\"csrfmiddlewaretoken\" value=\"...\">')\n"
                "        for name, field in self.fields.items():\n"
                "            req = ' *' if field.required else ''\n"
                "            html.append(f'  <div class=\"form-group\">')\n"
                "            html.append(f'    <label for=\"{name}\">{field.label}{req}</label>')\n"
                "            html.append(f'    {field.widget.render(name)}')\n"
                "            html.append(f'  </div>')\n"
                "        html.append('  <button type=\"submit\">Submit</button>')\n"
                "        html.append('</form>')\n"
                "        return '\\n'.join(html)\n\n"
                "# Define a contact form\n"
                "form = Form('ContactForm')\n"
                "form.add_field('name', FormField(\n"
                "    'CharField', 'Your Name',\n"
                "    Widget('text', {'placeholder': 'John Doe'}),\n"
                "    max_length=100\n"
                "))\n"
                "form.add_field('email', FormField(\n"
                "    'EmailField', 'Email Address',\n"
                "    Widget('email', {'placeholder': 'john@example.com'})\n"
                "))\n"
                "form.add_field('subject', FormField(\n"
                "    'ChoiceField', 'Subject',\n"
                "    Widget('select', {'choices': [\n"
                "        ('general', 'General Inquiry'),\n"
                "        ('support', 'Technical Support'),\n"
                "        ('feedback', 'Feedback'),\n"
                "    ]})\n"
                "))\n"
                "form.add_field('message', FormField(\n"
                "    'CharField', 'Message',\n"
                "    Widget('textarea', {'rows': '4'})\n"
                "))\n"
                "form.add_field('subscribe', FormField(\n"
                "    'BooleanField', 'Subscribe to newsletter',\n"
                "    Widget('checkbox'), required=False\n"
                "))\n\n"
                "print('=== Generated Form Class ===')\n"
                "print(form.generate_class_code())\n"
                "print()\n"
                "print('=== Rendered HTML ===')\n"
                "print(form.render_html())\n"
                "print()\n"
                "print(f'Total fields: {len(form.fields)}')\n"
                "print(f'Required: {sum(1 for f in form.fields.values() if f.required)}')\n"
                "print(f'Optional: {sum(1 for f in form.fields.values() if not f.required)}')"
            ),
        )

    # ------------------------------------------------------------------
    # 4. ModelForms (code_example)
    # ------------------------------------------------------------------

    def _forms_modelforms(self, module):
        return ModuleContent(
            module=module,
            title="ModelForms",
            content_type="code_example",
            order=4,
            content=(
                "ModelForm is one of Django\u2019s most powerful features. Instead of "
                "defining form fields by hand, ModelForm reads your model and "
                "generates the corresponding form fields automatically. This keeps "
                "your form in sync with your model and eliminates duplication.\n\n"
                "The inner Meta class controls which model to use and which fields "
                "to include. You can also:\n"
                "\u2022 Use fields to whitelist specific fields.\n"
                "\u2022 Use exclude to blacklist fields you don\u2019t want.\n"
                "\u2022 Override widgets to change how fields render.\n"
                "\u2022 Set labels and help_texts to customize the display.\n\n"
                "When you call form.save(), Django creates or updates the model "
                "instance for you. Pass commit=False if you need to modify the "
                "instance before saving to the database."
            ),
            code_snippet=(
                "from django import forms\n"
                "from django.db import models\n\n\n"
                "# Imagine this model exists\n"
                "class Article(models.Model):\n"
                "    title = models.CharField(max_length=200)\n"
                "    slug = models.SlugField(unique=True)\n"
                "    content = models.TextField()\n"
                "    category = models.ForeignKey('Category', on_delete=models.CASCADE)\n"
                "    tags = models.ManyToManyField('Tag', blank=True)\n"
                "    is_published = models.BooleanField(default=False)\n"
                "    created_at = models.DateTimeField(auto_now_add=True)\n\n\n"
                "# ModelForm auto-generates fields from the model\n"
                "class ArticleForm(forms.ModelForm):\n"
                "    class Meta:\n"
                "        model = Article\n"
                "        fields = ['title', 'content', 'category', 'tags', 'is_published']\n"
                "        # 'slug' and 'created_at' are excluded\n\n"
                "        widgets = {\n"
                "            'content': forms.Textarea(attrs={'rows': 10, 'cols': 80}),\n"
                "            'tags': forms.CheckboxSelectMultiple(),\n"
                "        }\n\n"
                "        labels = {\n"
                "            'is_published': 'Publish now?',\n"
                "        }\n\n"
                "        help_texts = {\n"
                "            'tags': 'Select one or more tags for this article.',\n"
                "        }\n\n\n"
                "# Using a ModelForm in a view\n"
                "def create_article(request):\n"
                "    if request.method == 'POST':\n"
                "        form = ArticleForm(request.POST)\n"
                "        if form.is_valid():\n"
                "            article = form.save(commit=False)\n"
                "            article.slug = slugify(article.title)\n"
                "            article.save()\n"
                "            form.save_m2m()  # Save ManyToMany fields\n"
                "            return redirect('article-detail', slug=article.slug)\n"
                "    else:\n"
                "        form = ArticleForm()\n"
                "    return render(request, 'articles/create.html', {'form': form})"
            ),
        )

    # ------------------------------------------------------------------
    # 5. Validation Demo (demo)
    # ------------------------------------------------------------------

    def _forms_validation_demo(self, module):
        return ModuleContent(
            module=module,
            title="Validation Demo",
            content_type="demo",
            order=5,
            content=(
                "See how Django validates form data! This demo simulates "
                "the full validation pipeline: each field checks its own rules, "
                "custom validators run next, and then the form performs cross-field "
                "validation via the clean() method. Try submitting invalid data "
                "to see how errors are collected and displayed."
            ),
            code_snippet=(
                "# Form Validation Simulator\n"
                "# Demonstrates how Django validates form data step by step\n\n"
                "import re\n\n"
                "class ValidationError(Exception):\n"
                "    def __init__(self, message):\n"
                "        self.message = message\n\n"
                "class Field:\n"
                "    def __init__(self, required=True, max_length=None,\n"
                "                 min_value=None, max_value=None):\n"
                "        self.required = required\n"
                "        self.max_length = max_length\n"
                "        self.min_value = min_value\n"
                "        self.max_value = max_value\n"
                "        self.validators = []\n\n"
                "    def validate(self, value):\n"
                "        errors = []\n"
                "        if self.required and not value:\n"
                "            errors.append('This field is required.')\n"
                "            return errors\n"
                "        if self.max_length and len(str(value)) > self.max_length:\n"
                "            errors.append(f'Max length is {self.max_length} characters.')\n"
                "        if self.min_value is not None and value < self.min_value:\n"
                "            errors.append(f'Value must be at least {self.min_value}.')\n"
                "        if self.max_value is not None and value > self.max_value:\n"
                "            errors.append(f'Value must be at most {self.max_value}.')\n"
                "        for validator in self.validators:\n"
                "            try:\n"
                "                validator(value)\n"
                "            except ValidationError as e:\n"
                "                errors.append(e.message)\n"
                "        return errors\n\n"
                "class EmailField(Field):\n"
                "    def validate(self, value):\n"
                "        errors = super().validate(value)\n"
                "        if value and not re.match(r'^[\\w.+-]+@[\\w-]+\\.[\\w.]+$', str(value)):\n"
                "            errors.append('Enter a valid email address.')\n"
                "        return errors\n\n"
                "class Form:\n"
                "    def __init__(self, data):\n"
                "        self.data = data\n"
                "        self.errors = {}\n"
                "        self.cleaned_data = {}\n\n"
                "    def is_valid(self):\n"
                "        for name, field in self.fields.items():\n"
                "            value = self.data.get(name, '')\n"
                "            field_errors = field.validate(value)\n"
                "            if field_errors:\n"
                "                self.errors[name] = field_errors\n"
                "            else:\n"
                "                self.cleaned_data[name] = value\n"
                "        # Cross-field validation\n"
                "        try:\n"
                "            self.clean()\n"
                "        except ValidationError as e:\n"
                "            self.errors['__all__'] = [e.message]\n"
                "        return len(self.errors) == 0\n\n"
                "    def clean(self):\n"
                "        pass  # Override for cross-field validation\n\n"
                "# Custom validator functions\n"
                "def validate_strong_password(value):\n"
                "    if len(value) < 8:\n"
                "        raise ValidationError('Password must be at least 8 characters.')\n"
                "    if not re.search(r'[A-Z]', value):\n"
                "        raise ValidationError('Password must contain an uppercase letter.')\n"
                "    if not re.search(r'[0-9]', value):\n"
                "        raise ValidationError('Password must contain a digit.')\n\n"
                "# Define a registration form with cross-field validation\n"
                "class RegistrationForm(Form):\n"
                "    fields = {\n"
                "        'username': Field(required=True, max_length=30),\n"
                "        'email': EmailField(required=True),\n"
                "        'age': Field(required=True, min_value=13, max_value=120),\n"
                "        'password': Field(required=True, max_length=128),\n"
                "        'bio': Field(required=False, max_length=500),\n"
                "    }\n\n"
                "# Add custom validator to password field\n"
                "RegistrationForm.fields['password'].validators.append(validate_strong_password)\n\n"
                "# ---- Test 1: Invalid Data ----\n"
                "print('=== Test 1: Invalid Data ===')\n"
                "form1 = RegistrationForm({\n"
                "    'username': '',\n"
                "    'email': 'not-an-email',\n"
                "    'age': 10,\n"
                "    'password': 'weak',\n"
                "    'bio': 'x' * 501,\n"
                "})\n"
                "if not form1.is_valid():\n"
                "    print('\\u2718 Form is INVALID. Errors:')\n"
                "    for field_name, errs in form1.errors.items():\n"
                "        for err in errs:\n"
                "            print(f'  {field_name}: {err}')\n\n"
                "# ---- Test 2: Valid Data ----\n"
                "print('\\n=== Test 2: Valid Data ===')\n"
                "form2 = RegistrationForm({\n"
                "    'username': 'django_learner',\n"
                "    'email': 'learner@example.com',\n"
                "    'age': 25,\n"
                "    'password': 'Str0ngPass!',\n"
                "    'bio': 'I love Django!',\n"
                "})\n"
                "if form2.is_valid():\n"
                "    print('\\u2714 Form is VALID. Cleaned data:')\n"
                "    for key, value in form2.cleaned_data.items():\n"
                "        print(f'  {key}: {value}')\n\n"
                "# ---- Test 3: Partial Errors ----\n"
                "print('\\n=== Test 3: Partial Errors ===')\n"
                "form3 = RegistrationForm({\n"
                "    'username': 'valid_user',\n"
                "    'email': 'bad-email',\n"
                "    'age': 25,\n"
                "    'password': 'GoodPass1',\n"
                "    'bio': '',\n"
                "})\n"
                "form3.is_valid()\n"
                "print(f'Valid fields: {list(form3.cleaned_data.keys())}')\n"
                "print(f'Invalid fields: {list(form3.errors.keys())}')\n"
                "for field_name, errs in form3.errors.items():\n"
                "    for err in errs:\n"
                "        print(f'  {field_name}: {err}')"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Built-in Validators (code_example)
    # ------------------------------------------------------------------

    def _forms_builtin_validators(self, module):
        return ModuleContent(
            module=module,
            title="Built-in Validators",
            content_type="code_example",
            order=6,
            content=(
                "Django ships with a rich set of built-in validators that cover "
                "the most common validation needs. You can attach them to any "
                "form field or model field using the validators parameter.\n\n"
                "Commonly used validators:\n"
                "\u2022 MinValueValidator / MaxValueValidator \u2014 enforce numeric bounds\n"
                "\u2022 MinLengthValidator / MaxLengthValidator \u2014 enforce string length\n"
                "\u2022 RegexValidator \u2014 match a value against a regular expression\n"
                "\u2022 EmailValidator \u2014 validate email format (used by EmailField)\n"
                "\u2022 URLValidator \u2014 validate URL format (used by URLField)\n"
                "\u2022 validate_slug \u2014 ensure a value contains only letters, numbers, "
                "hyphens, and underscores\n"
                "\u2022 FileExtensionValidator \u2014 restrict allowed file extensions\n\n"
                "Each validator is a callable that raises a ValidationError if the "
                "value does not meet its criteria."
            ),
            code_snippet=(
                "from django.core.validators import (\n"
                "    MinValueValidator,\n"
                "    MaxValueValidator,\n"
                "    MinLengthValidator,\n"
                "    MaxLengthValidator,\n"
                "    RegexValidator,\n"
                "    EmailValidator,\n"
                "    URLValidator,\n"
                "    FileExtensionValidator,\n"
                ")\n"
                "from django import forms\n\n\n"
                "class ProductForm(forms.Form):\n"
                "    # Numeric range validation\n"
                "    price = forms.DecimalField(\n"
                "        validators=[\n"
                "            MinValueValidator(0.01, message='Price must be positive.'),\n"
                "            MaxValueValidator(99999.99, message='Price is too high.'),\n"
                "        ]\n"
                "    )\n\n"
                "    # String length validation\n"
                "    description = forms.CharField(\n"
                "        widget=forms.Textarea,\n"
                "        validators=[\n"
                "            MinLengthValidator(10, message='Description too short.'),\n"
                "            MaxLengthValidator(1000, message='Description too long.'),\n"
                "        ]\n"
                "    )\n\n"
                "    # Regex validation (SKU format: 3 letters + 4 digits)\n"
                "    sku = forms.CharField(\n"
                "        validators=[\n"
                "            RegexValidator(\n"
                "                regex=r'^[A-Z]{3}\\d{4}$',\n"
                "                message='SKU must be 3 uppercase letters + 4 digits (e.g. ABC1234).',\n"
                "            )\n"
                "        ]\n"
                "    )\n\n"
                "    # Email validation (custom error message)\n"
                "    supplier_email = forms.CharField(\n"
                "        validators=[\n"
                "            EmailValidator(message='Enter a valid supplier email.')\n"
                "        ]\n"
                "    )\n\n"
                "    # URL validation\n"
                "    product_url = forms.CharField(\n"
                "        required=False,\n"
                "        validators=[\n"
                "            URLValidator(message='Enter a valid product URL.')\n"
                "        ]\n"
                "    )\n\n"
                "    # File extension validation\n"
                "    image = forms.FileField(\n"
                "        required=False,\n"
                "        validators=[\n"
                "            FileExtensionValidator(\n"
                "                allowed_extensions=['jpg', 'jpeg', 'png', 'webp'],\n"
                "                message='Only JPG, PNG, and WebP images are allowed.',\n"
                "            )\n"
                "        ]\n"
                "    )"
            ),
        )

    # ------------------------------------------------------------------
    # 7. Custom Validators (code_example)
    # ------------------------------------------------------------------

    def _forms_custom_validators(self, module):
        return ModuleContent(
            module=module,
            title="Custom Validators",
            content_type="code_example",
            order=7,
            content=(
                "When built-in validators are not enough, Django lets you write "
                "custom validators as simple functions or as callable classes. A "
                "validator receives a value and raises a ValidationError if the "
                "value is invalid.\n\n"
                "Function validators are great for one-off checks. Class-based "
                "validators are useful when you need configurable parameters, "
                "like a minimum word count or a list of forbidden words.\n\n"
                "Below are practical examples: a phone number validator, a "
                "password strength validator, and a configurable forbidden-words "
                "checker."
            ),
            code_snippet=(
                "import re\n"
                "from django.core.exceptions import ValidationError\n"
                "from django.utils.deconstruct import deconstructible\n\n\n"
                "# 1. Phone number validator (function-based)\n"
                "def validate_phone_number(value):\n"
                "    \"\"\"Accept formats: +1-555-123-4567, (555) 123-4567, 5551234567\"\"\"\n"
                "    pattern = r'^\\+?1?[-.\\s]?\\(?\\d{3}\\)?[-.\\s]?\\d{3}[-.\\s]?\\d{4}$'\n"
                "    if not re.match(pattern, value):\n"
                "        raise ValidationError(\n"
                "            'Enter a valid phone number (e.g. +1-555-123-4567).'\n"
                "        )\n\n\n"
                "# 2. Password strength validator (function-based)\n"
                "def validate_password_strength(value):\n"
                "    errors = []\n"
                "    if len(value) < 8:\n"
                "        errors.append('Password must be at least 8 characters.')\n"
                "    if not re.search(r'[A-Z]', value):\n"
                "        errors.append('Password must contain an uppercase letter.')\n"
                "    if not re.search(r'[a-z]', value):\n"
                "        errors.append('Password must contain a lowercase letter.')\n"
                "    if not re.search(r'[0-9]', value):\n"
                "        errors.append('Password must contain a digit.')\n"
                "    if not re.search(r'[!@#$%^&*(),.?\":{}|<>]', value):\n"
                "        errors.append('Password must contain a special character.')\n"
                "    if errors:\n"
                "        raise ValidationError(errors)\n\n\n"
                "# 3. Forbidden words validator (class-based, configurable)\n"
                "@deconstructible\n"
                "class ForbiddenWordsValidator:\n"
                "    def __init__(self, forbidden_words=None):\n"
                "        self.forbidden_words = forbidden_words or ['spam', 'scam', 'hack']\n\n"
                "    def __call__(self, value):\n"
                "        lower_value = value.lower()\n"
                "        found = [w for w in self.forbidden_words if w in lower_value]\n"
                "        if found:\n"
                "            raise ValidationError(\n"
                "                f'Text contains forbidden words: {\", \".join(found)}'\n"
                "            )\n\n"
                "    def __eq__(self, other):\n"
                "        return (\n"
                "            isinstance(other, ForbiddenWordsValidator)\n"
                "            and self.forbidden_words == other.forbidden_words\n"
                "        )\n\n\n"
                "# Using custom validators on form fields\n"
                "from django import forms\n\n\n"
                "class SignUpForm(forms.Form):\n"
                "    phone = forms.CharField(\n"
                "        validators=[validate_phone_number]\n"
                "    )\n"
                "    password = forms.CharField(\n"
                "        widget=forms.PasswordInput,\n"
                "        validators=[validate_password_strength]\n"
                "    )\n"
                "    bio = forms.CharField(\n"
                "        widget=forms.Textarea,\n"
                "        validators=[ForbiddenWordsValidator()]\n"
                "    )"
            ),
        )

    # ------------------------------------------------------------------
    # 8. CSRF Protection (explanation)
    # ------------------------------------------------------------------

    def _forms_csrf_protection(self, module):
        return ModuleContent(
            module=module,
            title="CSRF Protection",
            content_type="explanation",
            order=8,
            content=(
                "Cross-Site Request Forgery (CSRF) is an attack where a malicious "
                "site tricks a user\u2019s browser into submitting a form to your site "
                "using the user\u2019s existing session. Django protects against this by "
                "default using CSRF tokens.\n\n"
                "How it works:\n"
                "1. Django generates a unique, secret token for each user session.\n"
                "2. The {% csrf_token %} template tag inserts a hidden input field "
                "containing this token into your form.\n"
                "3. When the form is submitted, Django\u2019s CsrfViewMiddleware checks "
                "that the submitted token matches the one stored in the session.\n"
                "4. If the token is missing or does not match, Django rejects the "
                "request with a 403 Forbidden error.\n\n"
                "In your templates, always include the token inside <form> tags:\n\n"
                "  <form method=\"post\">\n"
                "      {% csrf_token %}\n"
                "      {{ form.as_p }}\n"
                "      <button type=\"submit\">Submit</button>\n"
                "  </form>\n\n"
                "For AJAX requests, you need to include the token in the request "
                "header. The conventional approach is to read the csrftoken cookie "
                "and set the X-CSRFToken header:\n\n"
                "  fetch('/api/endpoint/', {\n"
                "      method: 'POST',\n"
                "      headers: {\n"
                "          'X-CSRFToken': getCookie('csrftoken'),\n"
                "          'Content-Type': 'application/json',\n"
                "      },\n"
                "      body: JSON.stringify(data),\n"
                "  });\n\n"
                "Best practices:\n"
                "\u2022 Always include {% csrf_token %} in every HTML form that uses POST.\n"
                "\u2022 For AJAX requests, include the token in the X-CSRFToken header.\n"
                "\u2022 Never disable CSRF protection unless you have a very good reason "
                "(like a public API endpoint that uses token-based authentication).\n"
                "\u2022 Use the @csrf_exempt decorator sparingly and only on views that "
                "have alternative authentication mechanisms.\n"
                "\u2022 In Django REST Framework, CSRF is handled differently \u2014 DRF uses "
                "its own authentication classes that bypass CSRF for token-based auth."
            ),
        )

    # ==================================================================
    # Authentication and Authorization module (6.2)
    # ==================================================================

    def _seed_auth_module(self):
        self.stdout.write("Seeding Authentication and Authorization module...")

        category, created = Category.objects.get_or_create(
            slug="authentication",
            defaults={
                "name": "Authentication",
                "icon": "shield-check",
                "description": "Learn how Django handles user authentication, permissions, and authorization.",
                "order": 6,
            },
        )
        self.stdout.write(
            f"  Category 'Authentication': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="authentication-and-authorization",
            defaults={
                "title": "Authentication and Authorization",
                "description": (
                    "Learn how to implement secure user authentication with "
                    "Django's built-in auth framework, manage permissions and "
                    "groups, create custom user models, and protect views with "
                    "decorators and mixins."
                ),
                "category": category,
                "difficulty": "intermediate",
                "order": 2,
                "estimated_time": 55,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Authentication and Authorization': "
            f"{'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="forms-and-validation").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Forms and Validation")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_auth_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_auth_sections(self, module):
        return [
            self._auth_authentication_system(module),
            self._auth_registration_login_code(module),
            self._auth_registration_login_demo(module),
            self._auth_decorators_mixins(module),
            self._auth_permissions_demo(module),
            self._auth_groups_permissions(module),
            self._auth_custom_user_model(module),
            self._auth_password_management(module),
        ]

    # ------------------------------------------------------------------
    # 1. Django's Authentication System (explanation)
    # ------------------------------------------------------------------

    def _auth_authentication_system(self, module):
        return ModuleContent(
            module=module,
            title="Django's Authentication System",
            content_type="explanation",
            order=1,
            content=(
                "Django ships with a full-featured authentication system in the "
                "django.contrib.auth package. It handles user accounts, groups, "
                "permissions, and cookie-based user sessions out of the box.\n\n"
                "Core components:\n\n"
                "User model \u2014 The default User model provides fields for username, "
                "password, email, first_name, last_name, and boolean flags like "
                "is_active, is_staff, and is_superuser. Passwords are never stored "
                "in plain text; Django hashes them using PBKDF2 by default.\n\n"
                "Authentication backends \u2014 Django uses a pluggable backend system "
                "to authenticate users. The default ModelBackend checks the "
                "username and password against the database. You can write custom "
                "backends to authenticate against LDAP, OAuth providers, tokens, "
                "or any other source. Multiple backends can be chained in the "
                "AUTHENTICATION_BACKENDS setting.\n\n"
                "Sessions \u2014 After a user logs in, Django creates a session and "
                "stores the session ID in a cookie. On each subsequent request, "
                "the SessionMiddleware reads the cookie and attaches the user "
                "object to request.user. If the user is not logged in, "
                "request.user is an AnonymousUser instance.\n\n"
                "The authentication flow:\n"
                "1. The user submits credentials (username + password).\n"
                "2. django.contrib.auth.authenticate() iterates over configured "
                "backends and calls each one's authenticate() method.\n"
                "3. If a backend returns a User object, authentication succeeds.\n"
                "4. django.contrib.auth.login() creates a session for that user.\n"
                "5. On subsequent requests, the middleware resolves request.user "
                "from the session.\n\n"
                "Django also provides built-in views for login, logout, password "
                "change, and password reset. These live in "
                "django.contrib.auth.views and can be used directly in your URL "
                "configuration or subclassed for customization."
            ),
        )

    # ------------------------------------------------------------------
    # 2. Registration and Login (code_example)
    # ------------------------------------------------------------------

    def _auth_registration_login_code(self, module):
        return ModuleContent(
            module=module,
            title="Registration and Login",
            content_type="code_example",
            order=2,
            content=(
                "Django provides built-in views for login and logout, but "
                "registration requires a custom view. Below you will see a "
                "typical registration view using UserCreationForm, a login view "
                "using Django's built-in LoginView, and a logout configuration.\n\n"
                "The UserCreationForm handles password confirmation and hashing "
                "automatically. For login, Django's AuthenticationForm validates "
                "credentials and the LoginView manages the session. After logout, "
                "Django clears the session data."
            ),
            code_snippet=(
                "# urls.py\n"
                "from django.contrib.auth import views as auth_views\n"
                "from django.urls import path\n"
                "from . import views\n\n"
                "urlpatterns = [\n"
                "    path('register/', views.register_view, name='register'),\n"
                "    path('login/', auth_views.LoginView.as_view(\n"
                "        template_name='accounts/login.html'\n"
                "    ), name='login'),\n"
                "    path('logout/', auth_views.LogoutView.as_view(\n"
                "        next_page='login'\n"
                "    ), name='logout'),\n"
                "]\n\n\n"
                "# views.py\n"
                "from django.shortcuts import render, redirect\n"
                "from django.contrib.auth.forms import UserCreationForm\n"
                "from django.contrib.auth import login\n"
                "from django.contrib import messages\n\n\n"
                "def register_view(request):\n"
                "    if request.method == 'POST':\n"
                "        form = UserCreationForm(request.POST)\n"
                "        if form.is_valid():\n"
                "            user = form.save()\n"
                "            login(request, user)  # Auto-login after registration\n"
                "            messages.success(request, 'Account created!')\n"
                "            return redirect('home')\n"
                "    else:\n"
                "        form = UserCreationForm()\n"
                "    return render(request, 'accounts/register.html', {'form': form})\n\n\n"
                "# Custom login view with extra logic\n"
                "from django.contrib.auth.views import LoginView\n\n\n"
                "class CustomLoginView(LoginView):\n"
                "    template_name = 'accounts/login.html'\n\n"
                "    def form_valid(self, form):\n"
                "        # Add custom logic before login\n"
                "        remember_me = self.request.POST.get('remember_me')\n"
                "        if not remember_me:\n"
                "            self.request.session.set_expiry(0)  # Session expires on browser close\n"
                "        return super().form_valid(form)"
            ),
        )

    # ------------------------------------------------------------------
    # 3. Registration/Login Demo (demo)
    # ------------------------------------------------------------------

    def _auth_registration_login_demo(self, module):
        return ModuleContent(
            module=module,
            title="Registration/Login Demo",
            content_type="demo",
            order=3,
            content=(
                "This interactive demo simulates Django's user registration and "
                "login flow in plain Python. It maintains an in-memory user "
                "database, hashes passwords with a simple hash function, and "
                "walks through registration, duplicate detection, login with "
                "correct and incorrect credentials, and session tracking.\n\n"
                "Try modifying the demo to add new users or test different "
                "login scenarios."
            ),
            code_snippet=(
                "# Registration & Login Flow Simulator\n"
                "# Demonstrates Django's auth flow in plain Python\n\n"
                "import hashlib\n\n"
                "# --- Simple password hashing (Django uses PBKDF2 by default) ---\n"
                "def make_password(raw_password):\n"
                "    \"\"\"Hash a password (simplified version of Django's make_password).\"\"\"\n"
                "    salt = 'django-salt'\n"
                "    return hashlib.sha256(f'{salt}${raw_password}'.encode()).hexdigest()\n\n"
                "def check_password(raw_password, hashed):\n"
                "    \"\"\"Verify a password against its hash.\"\"\"\n"
                "    return make_password(raw_password) == hashed\n\n\n"
                "# --- In-memory user database ---\n"
                "USER_DB = {}\n"
                "SESSIONS = {}\n"
                "next_session_id = 1\n\n\n"
                "def register(username, email, password, password_confirm):\n"
                "    \"\"\"Register a new user (like Django's UserCreationForm).\"\"\"\n"
                "    print(f'\\n--- Registering user: {username} ---')\n\n"
                "    # Validation\n"
                "    if not username or not email or not password:\n"
                "        print('\\u2718 Error: All fields are required.')\n"
                "        return False\n"
                "    if password != password_confirm:\n"
                "        print('\\u2718 Error: Passwords do not match.')\n"
                "        return False\n"
                "    if len(password) < 8:\n"
                "        print('\\u2718 Error: Password must be at least 8 characters.')\n"
                "        return False\n"
                "    if username in USER_DB:\n"
                "        print(f'\\u2718 Error: Username \"{username}\" is already taken.')\n"
                "        return False\n\n"
                "    # Create user\n"
                "    USER_DB[username] = {\n"
                "        'email': email,\n"
                "        'password': make_password(password),\n"
                "        'is_active': True,\n"
                "    }\n"
                "    print(f'\\u2714 User \"{username}\" registered successfully!')\n"
                "    print(f'  Email: {email}')\n"
                "    print(f'  Password hash: {USER_DB[username][\"password\"][:20]}...')\n"
                "    return True\n\n\n"
                "def login(username, password):\n"
                "    \"\"\"Authenticate and create a session (like Django's login view).\"\"\"\n"
                "    global next_session_id\n"
                "    print(f'\\n--- Login attempt: {username} ---')\n\n"
                "    # Step 1: Find user\n"
                "    user = USER_DB.get(username)\n"
                "    if not user:\n"
                "        print('\\u2718 Error: Invalid username or password.')\n"
                "        return None\n\n"
                "    # Step 2: Check password\n"
                "    if not check_password(password, user['password']):\n"
                "        print('\\u2718 Error: Invalid username or password.')\n"
                "        return None\n\n"
                "    # Step 3: Check if active\n"
                "    if not user['is_active']:\n"
                "        print('\\u2718 Error: This account is disabled.')\n"
                "        return None\n\n"
                "    # Step 4: Create session\n"
                "    session_id = f'session_{next_session_id}'\n"
                "    next_session_id += 1\n"
                "    SESSIONS[session_id] = username\n"
                "    print(f'\\u2714 Login successful! Welcome, {username}.')\n"
                "    print(f'  Session ID: {session_id}')\n"
                "    return session_id\n\n\n"
                "def logout(session_id):\n"
                "    \"\"\"Destroy a session (like Django's logout view).\"\"\"\n"
                "    print(f'\\n--- Logout ---')\n"
                "    if session_id in SESSIONS:\n"
                "        user = SESSIONS.pop(session_id)\n"
                "        print(f'\\u2714 User \"{user}\" logged out. Session destroyed.')\n"
                "    else:\n"
                "        print('\\u2718 No active session found.')\n\n\n"
                "def get_current_user(session_id):\n"
                "    \"\"\"Resolve user from session (like Django's request.user).\"\"\"\n"
                "    username = SESSIONS.get(session_id)\n"
                "    if username:\n"
                "        return {'username': username, **USER_DB[username]}\n"
                "    return {'username': 'AnonymousUser', 'is_active': False}\n\n\n"
                "# ========================================\n"
                "# Run the demo\n"
                "# ========================================\n\n"
                "print('=== 1. Register Users ===')\n"
                "register('alice', 'alice@example.com', 'SecurePass1', 'SecurePass1')\n"
                "register('bob', 'bob@example.com', 'MyP@ssw0rd', 'MyP@ssw0rd')\n\n"
                "print('\\n=== 2. Duplicate Registration ===')\n"
                "register('alice', 'alice2@example.com', 'NewPass123', 'NewPass123')\n\n"
                "print('\\n=== 3. Registration Validation ===')\n"
                "register('charlie', 'charlie@example.com', 'short', 'short')\n"
                "register('dave', 'dave@example.com', 'Password1', 'Different1')\n\n"
                "print('\\n=== 4. Login ===')\n"
                "session = login('alice', 'SecurePass1')\n\n"
                "print('\\n=== 5. Failed Login ===')\n"
                "login('alice', 'WrongPassword')\n"
                "login('unknown_user', 'Password1')\n\n"
                "print('\\n=== 6. Check Current User ===')\n"
                "user = get_current_user(session)\n"
                "print(f'Current user: {user[\"username\"]} (email: {user[\"email\"]})')\n\n"
                "print('\\n=== 7. Logout ===')\n"
                "logout(session)\n\n"
                "print('\\n=== 8. After Logout ===')\n"
                "user = get_current_user(session)\n"
                "print(f'Current user: {user[\"username\"]}')\n\n"
                "print(f'\\nTotal registered users: {len(USER_DB)}')\n"
                "print(f'Active sessions: {len(SESSIONS)}')"
            ),
        )

    # ------------------------------------------------------------------
    # 4. Decorators and Mixins (code_example)
    # ------------------------------------------------------------------

    def _auth_decorators_mixins(self, module):
        return ModuleContent(
            module=module,
            title="Decorators and Mixins",
            content_type="code_example",
            order=4,
            content=(
                "Django provides decorators for function-based views and mixins "
                "for class-based views to control access. These are the primary "
                "tools for protecting views from unauthorized access.\n\n"
                "Key decorators:\n"
                "\u2022 @login_required \u2014 Redirects anonymous users to the login page.\n"
                "\u2022 @permission_required \u2014 Checks that the user has a specific "
                "permission before allowing access.\n"
                "\u2022 @user_passes_test \u2014 Accepts a callable that receives the user "
                "and returns True/False.\n\n"
                "Key mixins (for class-based views):\n"
                "\u2022 LoginRequiredMixin \u2014 CBV equivalent of @login_required.\n"
                "\u2022 PermissionRequiredMixin \u2014 CBV equivalent of @permission_required.\n"
                "\u2022 UserPassesTestMixin \u2014 CBV equivalent of @user_passes_test."
            ),
            code_snippet=(
                "from django.contrib.auth.decorators import (\n"
                "    login_required,\n"
                "    permission_required,\n"
                "    user_passes_test,\n"
                ")\n"
                "from django.contrib.auth.mixins import (\n"
                "    LoginRequiredMixin,\n"
                "    PermissionRequiredMixin,\n"
                "    UserPassesTestMixin,\n"
                ")\n"
                "from django.views.generic import ListView, DetailView\n"
                "from django.shortcuts import render\n\n\n"
                "# --- Function-Based View Decorators ---\n\n"
                "@login_required\n"
                "def dashboard(request):\n"
                "    \"\"\"Only authenticated users can access this view.\"\"\"\n"
                "    return render(request, 'dashboard.html')\n\n\n"
                "@login_required(login_url='/accounts/login/')\n"
                "def profile(request):\n"
                "    \"\"\"Custom login URL redirect.\"\"\"\n"
                "    return render(request, 'profile.html', {'user': request.user})\n\n\n"
                "@permission_required('blog.add_post', raise_exception=True)\n"
                "def create_post(request):\n"
                "    \"\"\"Only users with 'blog.add_post' permission can access.\"\"\"\n"
                "    return render(request, 'blog/create.html')\n\n\n"
                "def staff_check(user):\n"
                "    return user.is_staff\n\n\n"
                "@user_passes_test(staff_check)\n"
                "def admin_panel(request):\n"
                "    \"\"\"Only staff users can access.\"\"\"\n"
                "    return render(request, 'admin_panel.html')\n\n\n"
                "# --- Class-Based View Mixins ---\n\n"
                "class ArticleListView(LoginRequiredMixin, ListView):\n"
                "    \"\"\"Only authenticated users can see the article list.\"\"\"\n"
                "    model = Article\n"
                "    template_name = 'articles/list.html'\n"
                "    login_url = '/accounts/login/'\n"
                "    redirect_field_name = 'next'\n\n\n"
                "class ArticleDetailView(PermissionRequiredMixin, DetailView):\n"
                "    \"\"\"Only users with 'blog.view_article' permission.\"\"\"\n"
                "    model = Article\n"
                "    template_name = 'articles/detail.html'\n"
                "    permission_required = 'blog.view_article'\n"
                "    # For multiple permissions:\n"
                "    # permission_required = ('blog.view_article', 'blog.change_article')\n\n\n"
                "class AuthorOnlyView(UserPassesTestMixin, DetailView):\n"
                "    \"\"\"Only the author of the article can access.\"\"\"\n"
                "    model = Article\n"
                "    template_name = 'articles/edit.html'\n\n"
                "    def test_func(self):\n"
                "        article = self.get_object()\n"
                "        return self.request.user == article.author"
            ),
        )

    # ------------------------------------------------------------------
    # 5. Permissions Demo (demo)
    # ------------------------------------------------------------------

    def _auth_permissions_demo(self, module):
        return ModuleContent(
            module=module,
            title="Permissions Demo",
            content_type="demo",
            order=5,
            content=(
                "This interactive demo simulates Django's permission and group "
                "system in plain Python. It creates users with different roles, "
                "assigns permissions, and checks which users can access which "
                "views. Run the code to see how Django determines access control."
            ),
            code_snippet=(
                "# Django Permissions System Simulator\n"
                "# Demonstrates how permissions and groups work\n\n"
                "class Permission:\n"
                "    def __init__(self, codename, name):\n"
                "        self.codename = codename\n"
                "        self.name = name\n\n"
                "    def __repr__(self):\n"
                "        return f'Permission({self.codename!r})'\n\n\n"
                "class Group:\n"
                "    def __init__(self, name):\n"
                "        self.name = name\n"
                "        self.permissions = set()\n\n"
                "    def __repr__(self):\n"
                "        return f'Group({self.name!r})'\n\n\n"
                "class User:\n"
                "    def __init__(self, username, is_superuser=False, is_staff=False):\n"
                "        self.username = username\n"
                "        self.is_superuser = is_superuser\n"
                "        self.is_staff = is_staff\n"
                "        self.is_active = True\n"
                "        self.user_permissions = set()\n"
                "        self.groups = set()\n\n"
                "    def has_perm(self, perm_codename):\n"
                "        \"\"\"Check if user has a specific permission (like Django's has_perm).\"\"\"\n"
                "        if not self.is_active:\n"
                "            return False\n"
                "        if self.is_superuser:\n"
                "            return True\n"
                "        # Check direct permissions\n"
                "        if perm_codename in {p.codename for p in self.user_permissions}:\n"
                "            return True\n"
                "        # Check group permissions\n"
                "        for group in self.groups:\n"
                "            if perm_codename in {p.codename for p in group.permissions}:\n"
                "                return True\n"
                "        return False\n\n"
                "    def get_all_permissions(self):\n"
                "        \"\"\"Get all permissions from user + groups.\"\"\"\n"
                "        perms = {p.codename for p in self.user_permissions}\n"
                "        for group in self.groups:\n"
                "            perms |= {p.codename for p in group.permissions}\n"
                "        return perms\n\n\n"
                "# --- Define permissions (like Django auto-creates for each model) ---\n"
                "perms = {\n"
                "    'view_article': Permission('view_article', 'Can view article'),\n"
                "    'add_article': Permission('add_article', 'Can add article'),\n"
                "    'change_article': Permission('change_article', 'Can change article'),\n"
                "    'delete_article': Permission('delete_article', 'Can delete article'),\n"
                "    'publish_article': Permission('publish_article', 'Can publish article'),\n"
                "    'view_comment': Permission('view_comment', 'Can view comment'),\n"
                "    'moderate_comment': Permission('moderate_comment', 'Can moderate comment'),\n"
                "}\n\n"
                "# --- Create groups ---\n"
                "editors = Group('Editors')\n"
                "editors.permissions = {perms['view_article'], perms['add_article'],\n"
                "                       perms['change_article'], perms['view_comment']}\n\n"
                "moderators = Group('Moderators')\n"
                "moderators.permissions = {perms['view_article'], perms['view_comment'],\n"
                "                          perms['moderate_comment']}\n\n"
                "publishers = Group('Publishers')\n"
                "publishers.permissions = {perms['view_article'], perms['publish_article']}\n\n"
                "# --- Create users with different roles ---\n"
                "admin = User('admin', is_superuser=True, is_staff=True)\n"
                "editor = User('editor_jane')\n"
                "editor.groups = {editors}\n\n"
                "moderator = User('mod_bob')\n"
                "moderator.groups = {moderators}\n\n"
                "author = User('author_alice')\n"
                "author.user_permissions = {perms['view_article'], perms['add_article']}\n\n"
                "reader = User('reader_dave')\n"
                "reader.user_permissions = {perms['view_article'], perms['view_comment']}\n\n"
                "# --- Define views and their required permissions ---\n"
                "views = [\n"
                "    ('View Articles', 'view_article'),\n"
                "    ('Create Article', 'add_article'),\n"
                "    ('Edit Article', 'change_article'),\n"
                "    ('Delete Article', 'delete_article'),\n"
                "    ('Publish Article', 'publish_article'),\n"
                "    ('View Comments', 'view_comment'),\n"
                "    ('Moderate Comments', 'moderate_comment'),\n"
                "]\n\n"
                "users = [admin, editor, moderator, author, reader]\n\n"
                "# --- Check access ---\n"
                "print('=== Permission Matrix ===')\n"
                "header = f'{\"View\":<22}'\n"
                "for u in users:\n"
                "    header += f'{u.username:<16}'\n"
                "print(header)\n"
                "print('-' * len(header))\n\n"
                "for view_name, perm in views:\n"
                "    row = f'{view_name:<22}'\n"
                "    for u in users:\n"
                "        allowed = u.has_perm(perm)\n"
                "        symbol = '\\u2714' if allowed else '\\u2718'\n"
                "        row += f'{symbol:<16}'\n"
                "    print(row)\n\n"
                "print('\\n=== User Details ===')\n"
                "for u in users:\n"
                "    groups = ', '.join(g.name for g in u.groups) or 'None'\n"
                "    all_perms = u.get_all_permissions()\n"
                "    print(f'\\n{u.username}:')\n"
                "    print(f'  Superuser: {u.is_superuser}')\n"
                "    print(f'  Groups: {groups}')\n"
                "    if u.is_superuser:\n"
                "        print('  Permissions: ALL (superuser)')\n"
                "    else:\n"
                "        print(f'  Permissions: {sorted(all_perms)}')"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Groups and Permissions (code_example)
    # ------------------------------------------------------------------

    def _auth_groups_permissions(self, module):
        return ModuleContent(
            module=module,
            title="Groups and Permissions",
            content_type="code_example",
            order=6,
            content=(
                "Django automatically creates four permissions for every model: "
                "add, change, delete, and view. You can also define custom "
                "permissions in a model's Meta class.\n\n"
                "Groups let you bundle permissions together and assign them to "
                "users in bulk. A user inherits all permissions from every group "
                "they belong to, plus any permissions assigned directly.\n\n"
                "Below are examples of creating groups, assigning permissions, "
                "and checking permissions programmatically."
            ),
            code_snippet=(
                "from django.contrib.auth.models import User, Group, Permission\n"
                "from django.contrib.contenttypes.models import ContentType\n\n\n"
                "# --- Custom permissions on a model ---\n"
                "from django.db import models\n\n\n"
                "class Article(models.Model):\n"
                "    title = models.CharField(max_length=200)\n"
                "    is_published = models.BooleanField(default=False)\n\n"
                "    class Meta:\n"
                "        permissions = [\n"
                "            ('publish_article', 'Can publish article'),\n"
                "            ('feature_article', 'Can feature article on homepage'),\n"
                "        ]\n\n\n"
                "# --- Create groups and assign permissions ---\n\n"
                "# Get the content type for Article\n"
                "ct = ContentType.objects.get_for_model(Article)\n\n"
                "# Get or create permissions\n"
                "publish_perm = Permission.objects.get(\n"
                "    codename='publish_article', content_type=ct\n"
                ")\n"
                "feature_perm = Permission.objects.get(\n"
                "    codename='feature_article', content_type=ct\n"
                ")\n\n"
                "# Create an Editors group\n"
                "editors, created = Group.objects.get_or_create(name='Editors')\n"
                "editors.permissions.add(\n"
                "    Permission.objects.get(codename='add_article', content_type=ct),\n"
                "    Permission.objects.get(codename='change_article', content_type=ct),\n"
                "    Permission.objects.get(codename='view_article', content_type=ct),\n"
                ")\n\n"
                "# Create a Publishers group with extra permissions\n"
                "publishers, created = Group.objects.get_or_create(name='Publishers')\n"
                "publishers.permissions.set([\n"
                "    *editors.permissions.all(),  # Inherit editor permissions\n"
                "    publish_perm,\n"
                "    feature_perm,\n"
                "])\n\n\n"
                "# --- Assign users to groups ---\n\n"
                "user = User.objects.get(username='jane')\n"
                "user.groups.add(editors)\n\n"
                "# Assign a direct permission (not via group)\n"
                "user.user_permissions.add(publish_perm)\n\n\n"
                "# --- Check permissions programmatically ---\n\n"
                "# Single permission check\n"
                "if user.has_perm('myapp.publish_article'):\n"
                "    print('User can publish articles')\n\n"
                "# Multiple permissions (all must be True)\n"
                "if user.has_perms(['myapp.add_article', 'myapp.change_article']):\n"
                "    print('User can create and edit articles')\n\n"
                "# Get all permissions\n"
                "all_perms = user.get_all_permissions()\n"
                "print(f'All permissions: {all_perms}')\n\n"
                "# Check group membership\n"
                "if user.groups.filter(name='Editors').exists():\n"
                "    print('User is an Editor')"
            ),
        )

    # ------------------------------------------------------------------
    # 7. Custom User Model (code_example)
    # ------------------------------------------------------------------

    def _auth_custom_user_model(self, module):
        return ModuleContent(
            module=module,
            title="Custom User Model",
            content_type="code_example",
            order=7,
            content=(
                "Django strongly recommends creating a custom user model at the "
                "start of every project, even if the default User model seems "
                "sufficient. Changing the user model later is very difficult.\n\n"
                "There are two approaches:\n\n"
                "AbstractUser \u2014 Extends the default User model with extra fields "
                "while keeping the existing username-based authentication. This is "
                "the simplest approach when you just need to add fields.\n\n"
                "AbstractBaseUser \u2014 Gives you full control over the user model. "
                "You define every field yourself, including the field used for "
                "authentication. Use this when you want email-based login or a "
                "completely different user structure.\n\n"
                "Both approaches require setting AUTH_USER_MODEL in settings.py "
                "and creating a custom manager if using AbstractBaseUser."
            ),
            code_snippet=(
                "# --- Approach 1: AbstractUser (simple extension) ---\n\n"
                "from django.contrib.auth.models import AbstractUser\n"
                "from django.db import models\n\n\n"
                "class CustomUser(AbstractUser):\n"
                "    \"\"\"Extended user with extra profile fields.\"\"\"\n"
                "    bio = models.TextField(blank=True)\n"
                "    avatar = models.ImageField(upload_to='avatars/', blank=True)\n"
                "    date_of_birth = models.DateField(null=True, blank=True)\n"
                "    website = models.URLField(blank=True)\n\n"
                "    class Meta:\n"
                "        verbose_name = 'User'\n"
                "        verbose_name_plural = 'Users'\n\n\n"
                "# --- Approach 2: AbstractBaseUser (email-based login) ---\n\n"
                "from django.contrib.auth.models import (\n"
                "    AbstractBaseUser,\n"
                "    BaseUserManager,\n"
                "    PermissionsMixin,\n"
                ")\n\n\n"
                "class CustomUserManager(BaseUserManager):\n"
                "    \"\"\"Manager for email-based user model.\"\"\"\n\n"
                "    def create_user(self, email, password=None, **extra_fields):\n"
                "        if not email:\n"
                "            raise ValueError('Email is required')\n"
                "        email = self.normalize_email(email)\n"
                "        user = self.model(email=email, **extra_fields)\n"
                "        user.set_password(password)  # Hashes the password\n"
                "        user.save(using=self._db)\n"
                "        return user\n\n"
                "    def create_superuser(self, email, password=None, **extra_fields):\n"
                "        extra_fields.setdefault('is_staff', True)\n"
                "        extra_fields.setdefault('is_superuser', True)\n"
                "        return self.create_user(email, password, **extra_fields)\n\n\n"
                "class EmailUser(AbstractBaseUser, PermissionsMixin):\n"
                "    \"\"\"Custom user model with email as the login field.\"\"\"\n"
                "    email = models.EmailField(unique=True)\n"
                "    first_name = models.CharField(max_length=30, blank=True)\n"
                "    last_name = models.CharField(max_length=30, blank=True)\n"
                "    is_active = models.BooleanField(default=True)\n"
                "    is_staff = models.BooleanField(default=False)\n"
                "    date_joined = models.DateTimeField(auto_now_add=True)\n\n"
                "    objects = CustomUserManager()\n\n"
                "    USERNAME_FIELD = 'email'       # Field used for login\n"
                "    REQUIRED_FIELDS = ['first_name']  # Required when creating superuser\n\n"
                "    def __str__(self):\n"
                "        return self.email\n\n"
                "    def get_full_name(self):\n"
                "        return f'{self.first_name} {self.last_name}'.strip()\n\n\n"
                "# --- settings.py ---\n"
                "# AUTH_USER_MODEL = 'accounts.EmailUser'\n\n\n"
                "# --- admin.py ---\n"
                "from django.contrib import admin\n"
                "from django.contrib.auth.admin import UserAdmin\n\n\n"
                "class EmailUserAdmin(UserAdmin):\n"
                "    model = EmailUser\n"
                "    list_display = ('email', 'first_name', 'is_staff', 'is_active')\n"
                "    list_filter = ('is_staff', 'is_active')\n"
                "    ordering = ('email',)\n"
                "    fieldsets = (\n"
                "        (None, {'fields': ('email', 'password')}),\n"
                "        ('Personal info', {'fields': ('first_name', 'last_name')}),\n"
                "        ('Permissions', {'fields': ('is_active', 'is_staff',\n"
                "                                    'is_superuser', 'groups',\n"
                "                                    'user_permissions')}),\n"
                "    )\n"
                "    add_fieldsets = (\n"
                "        (None, {\n"
                "            'classes': ('wide',),\n"
                "            'fields': ('email', 'first_name', 'password1', 'password2'),\n"
                "        }),\n"
                "    )\n\n\n"
                "admin.site.register(EmailUser, EmailUserAdmin)"
            ),
        )

    # ------------------------------------------------------------------
    # 8. Password Management (explanation)
    # ------------------------------------------------------------------

    def _auth_password_management(self, module):
        return ModuleContent(
            module=module,
            title="Password Management",
            content_type="explanation",
            order=8,
            content=(
                "Django takes password security seriously. Passwords are never "
                "stored in plain text. Instead, Django uses a one-way hashing "
                "algorithm to convert the password into a fixed-length string "
                "that cannot be reversed.\n\n"
                "Password hashing \u2014 By default, Django uses PBKDF2 with a SHA256 "
                "hash and a random salt. The PASSWORD_HASHERS setting controls "
                "which algorithms are available. Django tries each hasher in "
                "order; the first one is used for new passwords, and the rest "
                "are accepted for verifying existing passwords. This lets you "
                "upgrade your hashing algorithm over time without invalidating "
                "existing passwords.\n\n"
                "Password validators \u2014 Django ships with four built-in validators "
                "configured in AUTH_PASSWORD_VALIDATORS:\n"
                "\u2022 UserAttributeSimilarityValidator \u2014 Rejects passwords that are "
                "too similar to the user's personal information.\n"
                "\u2022 MinimumLengthValidator \u2014 Enforces a minimum password length "
                "(default is 8 characters).\n"
                "\u2022 CommonPasswordValidator \u2014 Rejects passwords from a list of "
                "20,000 common passwords.\n"
                "\u2022 NumericPasswordValidator \u2014 Rejects passwords that are entirely "
                "numeric.\n\n"
                "Password reset flow:\n"
                "1. The user requests a password reset by entering their email.\n"
                "2. Django generates a one-time-use token and sends a reset link "
                "via email.\n"
                "3. The user clicks the link and enters a new password.\n"
                "4. Django validates the token, checks the new password against "
                "validators, and updates the hash.\n"
                "5. All existing sessions for that user are invalidated.\n\n"
                "Django provides four built-in views for the reset flow:\n"
                "\u2022 PasswordResetView \u2014 Shows the email form.\n"
                "\u2022 PasswordResetDoneView \u2014 Confirms the email was sent.\n"
                "\u2022 PasswordResetConfirmView \u2014 Shows the new password form.\n"
                "\u2022 PasswordResetCompleteView \u2014 Confirms the password was changed.\n\n"
                "You can include all four views in your URL configuration with a "
                "single line:\n\n"
                "  path('accounts/', include('django.contrib.auth.urls'))\n\n"
                "This registers login, logout, password_change, "
                "password_change_done, password_reset, password_reset_done, "
                "password_reset_confirm, and password_reset_complete URLs."
            ),
        )

    # ==================================================================
    # Class-Based Views module (6.3)
    # ==================================================================

    def _seed_cbv_module(self):
        self.stdout.write("Seeding Class-Based Views module...")

        category, created = Category.objects.get_or_create(
            slug="views",
            defaults={
                "name": "Views",
                "icon": "eye",
                "description": "Learn how Django views handle requests and return responses.",
                "order": 2,
            },
        )
        self.stdout.write(
            f"  Category 'Views': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="class-based-views",
            defaults={
                "title": "Class-Based Views",
                "description": (
                    "Master Django's class-based views including generic views, "
                    "mixins, method resolution order, and advanced patterns for "
                    "building reusable, DRY view logic."
                ),
                "category": category,
                "difficulty": "intermediate",
                "order": 3,
                "estimated_time": 50,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Class-Based Views': "
            f"{'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="views-and-urls").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Views and URL Patterns")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_cbv_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_cbv_sections(self, module):
        return [
            self._cbv_understanding_cbvs(module),
            self._cbv_generic_views_overview(module),
            self._cbv_vs_fbv_comparison(module),
            self._cbv_method_resolution_order(module),
            self._cbv_builtin_mixins(module),
            self._cbv_custom_mixins(module),
            self._cbv_generic_view_flowchart(module),
            self._cbv_advanced_patterns(module),
        ]

    # ------------------------------------------------------------------
    # 1. Understanding Class-Based Views (explanation)
    # ------------------------------------------------------------------

    def _cbv_understanding_cbvs(self, module):
        return ModuleContent(
            module=module,
            title="Understanding Class-Based Views",
            content_type="explanation",
            order=1,
            content=(
                "Class-Based Views (CBVs) are an alternative to function-based "
                "views that use Python classes to handle HTTP requests. They "
                "provide structure, reusability, and a clean way to organize "
                "view logic using object-oriented principles.\n\n"
                "The View base class\n\n"
                "Every CBV inherits from django.views.View. This base class "
                "provides the core machinery that makes CBVs work:\n\n"
                "as_view() \u2014 A class method that returns a callable view function. "
                "This is what you pass to your URL configuration. It creates an "
                "instance of the view class for each request, ensuring views are "
                "thread-safe. Example: path('items/', ItemView.as_view())\n\n"
                "dispatch() \u2014 The entry point for every request. It inspects "
                "request.method and routes the request to the appropriate handler "
                "method (get, post, put, patch, delete). If the HTTP method is "
                "not supported, it returns a 405 Method Not Allowed response.\n\n"
                "setup() \u2014 Called before dispatch(). It stores the request, args, "
                "and kwargs as instance attributes so they are available "
                "throughout the view.\n\n"
                "The request/response cycle for a CBV:\n"
                "1. Django calls YourView.as_view()(request, *args, **kwargs)\n"
                "2. as_view() creates a new instance of YourView\n"
                "3. setup() stores request, args, kwargs on the instance\n"
                "4. dispatch() reads request.method and calls self.get() or "
                "self.post() accordingly\n"
                "5. Your handler method processes the request and returns an "
                "HttpResponse\n\n"
                "Why use CBVs?\n"
                "\u2022 Reusability \u2014 Common patterns are encapsulated in base classes "
                "and mixins that you can inherit and customize.\n"
                "\u2022 DRY code \u2014 Instead of repeating boilerplate in every view "
                "function, you override only the parts that differ.\n"
                "\u2022 Separation of HTTP methods \u2014 GET and POST logic live in "
                "separate methods instead of if/else branches.\n"
                "\u2022 Composition via mixins \u2014 You can combine multiple mixins to "
                "build views with exactly the features you need."
            ),
        )

    # ------------------------------------------------------------------
    # 2. Generic Views Overview (code_example)
    # ------------------------------------------------------------------

    def _cbv_generic_views_overview(self, module):
        return ModuleContent(
            module=module,
            title="Generic Views Overview",
            content_type="code_example",
            order=2,
            content=(
                "Django's generic views handle the most common web patterns out "
                "of the box. Instead of writing the same list/detail/create/update/"
                "delete logic over and over, you configure a generic view with "
                "your model and template, and Django does the rest.\n\n"
                "The five most-used generic views:\n"
                "\u2022 ListView \u2014 Displays a list of objects from a queryset.\n"
                "\u2022 DetailView \u2014 Displays a single object looked up by pk or slug.\n"
                "\u2022 CreateView \u2014 Renders a form and creates a new object on POST.\n"
                "\u2022 UpdateView \u2014 Renders a pre-filled form and updates an object.\n"
                "\u2022 DeleteView \u2014 Confirms and deletes an object.\n\n"
                "Each generic view provides sensible defaults that you can "
                "override by setting class attributes or overriding methods."
            ),
            code_snippet=(
                "from django.views.generic import (\n"
                "    ListView, DetailView, CreateView, UpdateView, DeleteView\n"
                ")\n"
                "from django.urls import reverse_lazy\n"
                "from .models import Article\n"
                "from .forms import ArticleForm\n\n\n"
                "# ListView - Display all published articles\n"
                "class ArticleListView(ListView):\n"
                "    model = Article\n"
                "    template_name = 'articles/list.html'\n"
                "    context_object_name = 'articles'\n"
                "    paginate_by = 10\n\n"
                "    def get_queryset(self):\n"
                "        return Article.objects.filter(is_published=True)\n\n\n"
                "# DetailView - Display a single article by slug\n"
                "class ArticleDetailView(DetailView):\n"
                "    model = Article\n"
                "    template_name = 'articles/detail.html'\n"
                "    context_object_name = 'article'\n"
                "    slug_url_kwarg = 'slug'  # default, shown for clarity\n\n\n"
                "# CreateView - Form to create a new article\n"
                "class ArticleCreateView(CreateView):\n"
                "    model = Article\n"
                "    form_class = ArticleForm\n"
                "    template_name = 'articles/form.html'\n"
                "    success_url = reverse_lazy('article-list')\n\n"
                "    def form_valid(self, form):\n"
                "        form.instance.author = self.request.user\n"
                "        return super().form_valid(form)\n\n\n"
                "# UpdateView - Form to edit an existing article\n"
                "class ArticleUpdateView(UpdateView):\n"
                "    model = Article\n"
                "    form_class = ArticleForm\n"
                "    template_name = 'articles/form.html'\n\n"
                "    def get_success_url(self):\n"
                "        return reverse_lazy('article-detail', kwargs={'slug': self.object.slug})\n\n\n"
                "# DeleteView - Confirm and delete an article\n"
                "class ArticleDeleteView(DeleteView):\n"
                "    model = Article\n"
                "    template_name = 'articles/confirm_delete.html'\n"
                "    success_url = reverse_lazy('article-list')\n\n\n"
                "# URL configuration\n"
                "# urls.py\n"
                "from django.urls import path\n\n"
                "urlpatterns = [\n"
                "    path('', ArticleListView.as_view(), name='article-list'),\n"
                "    path('<slug:slug>/', ArticleDetailView.as_view(), name='article-detail'),\n"
                "    path('new/', ArticleCreateView.as_view(), name='article-create'),\n"
                "    path('<slug:slug>/edit/', ArticleUpdateView.as_view(), name='article-update'),\n"
                "    path('<slug:slug>/delete/', ArticleDeleteView.as_view(), name='article-delete'),\n"
                "]"
            ),
        )

    # ------------------------------------------------------------------
    # 3. CBV vs FBV Comparison (demo)
    # ------------------------------------------------------------------

    def _cbv_vs_fbv_comparison(self, module):
        return ModuleContent(
            module=module,
            title="CBV vs FBV Comparison",
            content_type="demo",
            order=3,
            content=(
                "This interactive demo shows the same CRUD functionality "
                "implemented as both a function-based view and a class-based "
                "view. Run the code to see how each approach handles listing, "
                "creating, updating, and deleting items. Notice how the CBV "
                "version separates HTTP methods into distinct class methods "
                "while the FBV uses if/else branching."
            ),
            code_snippet=(
                "# CBV vs FBV Comparison Demo\n"
                "# Simulates both approaches with a simple in-memory CRUD app\n\n"
                "# --- Shared data store ---\n"
                "class Database:\n"
                "    def __init__(self):\n"
                "        self.items = {}\n"
                "        self._next_id = 1\n\n"
                "    def create(self, title, content):\n"
                "        item_id = self._next_id\n"
                "        self._next_id += 1\n"
                "        self.items[item_id] = {'id': item_id, 'title': title, 'content': content}\n"
                "        return self.items[item_id]\n\n"
                "    def get(self, item_id):\n"
                "        return self.items.get(item_id)\n\n"
                "    def get_all(self):\n"
                "        return list(self.items.values())\n\n"
                "    def update(self, item_id, title, content):\n"
                "        if item_id in self.items:\n"
                "            self.items[item_id].update({'title': title, 'content': content})\n"
                "            return self.items[item_id]\n"
                "        return None\n\n"
                "    def delete(self, item_id):\n"
                "        return self.items.pop(item_id, None)\n\n\n"
                "class Request:\n"
                "    def __init__(self, method, data=None):\n"
                "        self.method = method\n"
                "        self.data = data or {}\n\n\n"
                "# ============================================================\n"
                "# FUNCTION-BASED VIEW APPROACH\n"
                "# ============================================================\n\n"
                "def article_list_fbv(request, db):\n"
                "    \"\"\"FBV: List all articles or create a new one.\"\"\"\n"
                "    if request.method == 'GET':\n"
                "        articles = db.get_all()\n"
                "        return {'status': 200, 'articles': articles}\n"
                "    elif request.method == 'POST':\n"
                "        article = db.create(request.data['title'], request.data['content'])\n"
                "        return {'status': 201, 'article': article}\n"
                "    else:\n"
                "        return {'status': 405, 'error': 'Method not allowed'}\n\n\n"
                "def article_detail_fbv(request, db, article_id):\n"
                "    \"\"\"FBV: Retrieve, update, or delete a single article.\"\"\"\n"
                "    article = db.get(article_id)\n"
                "    if not article:\n"
                "        return {'status': 404, 'error': 'Not found'}\n\n"
                "    if request.method == 'GET':\n"
                "        return {'status': 200, 'article': article}\n"
                "    elif request.method == 'PUT':\n"
                "        updated = db.update(article_id, request.data['title'], request.data['content'])\n"
                "        return {'status': 200, 'article': updated}\n"
                "    elif request.method == 'DELETE':\n"
                "        db.delete(article_id)\n"
                "        return {'status': 204, 'message': 'Deleted'}\n"
                "    else:\n"
                "        return {'status': 405, 'error': 'Method not allowed'}\n\n\n"
                "# ============================================================\n"
                "# CLASS-BASED VIEW APPROACH\n"
                "# ============================================================\n\n"
                "class View:\n"
                "    \"\"\"Minimal View base class (mirrors django.views.View).\"\"\"\n"
                "    def dispatch(self, request, **kwargs):\n"
                "        handler = getattr(self, request.method.lower(), None)\n"
                "        if handler is None:\n"
                "            return {'status': 405, 'error': 'Method not allowed'}\n"
                "        return handler(request, **kwargs)\n\n\n"
                "class ArticleListView(View):\n"
                "    \"\"\"CBV: Each HTTP method is a separate, clean method.\"\"\"\n"
                "    def __init__(self, db):\n"
                "        self.db = db\n\n"
                "    def get(self, request, **kwargs):\n"
                "        return {'status': 200, 'articles': self.db.get_all()}\n\n"
                "    def post(self, request, **kwargs):\n"
                "        article = self.db.create(request.data['title'], request.data['content'])\n"
                "        return {'status': 201, 'article': article}\n\n\n"
                "class ArticleDetailView(View):\n"
                "    \"\"\"CBV: Detail view with get, put, delete methods.\"\"\"\n"
                "    def __init__(self, db):\n"
                "        self.db = db\n\n"
                "    def get_object(self, article_id):\n"
                "        return self.db.get(article_id)\n\n"
                "    def get(self, request, **kwargs):\n"
                "        obj = self.get_object(kwargs['article_id'])\n"
                "        if not obj:\n"
                "            return {'status': 404, 'error': 'Not found'}\n"
                "        return {'status': 200, 'article': obj}\n\n"
                "    def put(self, request, **kwargs):\n"
                "        obj = self.get_object(kwargs['article_id'])\n"
                "        if not obj:\n"
                "            return {'status': 404, 'error': 'Not found'}\n"
                "        updated = self.db.update(\n"
                "            kwargs['article_id'], request.data['title'], request.data['content']\n"
                "        )\n"
                "        return {'status': 200, 'article': updated}\n\n"
                "    def delete(self, request, **kwargs):\n"
                "        obj = self.get_object(kwargs['article_id'])\n"
                "        if not obj:\n"
                "            return {'status': 404, 'error': 'Not found'}\n"
                "        self.db.delete(kwargs['article_id'])\n"
                "        return {'status': 204, 'message': 'Deleted'}\n\n\n"
                "# ============================================================\n"
                "# RUN BOTH APPROACHES SIDE BY SIDE\n"
                "# ============================================================\n\n"
                "print('=' * 60)\n"
                "print('FUNCTION-BASED VIEWS')\n"
                "print('=' * 60)\n\n"
                "db_fbv = Database()\n\n"
                "# Create\n"
                "req = Request('POST', {'title': 'Hello Django', 'content': 'FBV article'})\n"
                "result = article_list_fbv(req, db_fbv)\n"
                "print(f'CREATE  -> {result}')\n\n"
                "# List\n"
                "req = Request('GET')\n"
                "result = article_list_fbv(req, db_fbv)\n"
                "print(f'LIST    -> {result}')\n\n"
                "# Update\n"
                "req = Request('PUT', {'title': 'Hello Django (edited)', 'content': 'Updated!'})\n"
                "result = article_detail_fbv(req, db_fbv, 1)\n"
                "print(f'UPDATE  -> {result}')\n\n"
                "# Detail\n"
                "req = Request('GET')\n"
                "result = article_detail_fbv(req, db_fbv, 1)\n"
                "print(f'DETAIL  -> {result}')\n\n"
                "# Delete\n"
                "req = Request('DELETE')\n"
                "result = article_detail_fbv(req, db_fbv, 1)\n"
                "print(f'DELETE  -> {result}')\n\n"
                "print()\n"
                "print('=' * 60)\n"
                "print('CLASS-BASED VIEWS')\n"
                "print('=' * 60)\n\n"
                "db_cbv = Database()\n"
                "list_view = ArticleListView(db_cbv)\n"
                "detail_view = ArticleDetailView(db_cbv)\n\n"
                "# Create\n"
                "req = Request('POST', {'title': 'Hello Django', 'content': 'CBV article'})\n"
                "result = list_view.dispatch(req)\n"
                "print(f'CREATE  -> {result}')\n\n"
                "# List\n"
                "req = Request('GET')\n"
                "result = list_view.dispatch(req)\n"
                "print(f'LIST    -> {result}')\n\n"
                "# Update\n"
                "req = Request('PUT', {'title': 'Hello Django (edited)', 'content': 'Updated!'})\n"
                "result = detail_view.dispatch(req, article_id=1)\n"
                "print(f'UPDATE  -> {result}')\n\n"
                "# Detail\n"
                "req = Request('GET')\n"
                "result = detail_view.dispatch(req, article_id=1)\n"
                "print(f'DETAIL  -> {result}')\n\n"
                "# Delete\n"
                "req = Request('DELETE')\n"
                "result = detail_view.dispatch(req, article_id=1)\n"
                "print(f'DELETE  -> {result}')\n\n"
                "print()\n"
                "print('Key Differences:')\n"
                "print('  FBV: Uses if/elif branches to handle HTTP methods')\n"
                "print('  CBV: Each HTTP method is a separate, named method')\n"
                "print('  CBV: dispatch() routes requests automatically')\n"
                "print('  CBV: Easier to extend via inheritance and mixins')"
            ),
        )

    # ------------------------------------------------------------------
    # 4. Method Resolution Order (demo)
    # ------------------------------------------------------------------

    def _cbv_method_resolution_order(self, module):
        return ModuleContent(
            module=module,
            title="Method Resolution Order",
            content_type="demo",
            order=4,
            content=(
                "Python uses the C3 linearization algorithm to determine the "
                "Method Resolution Order (MRO) \u2014 the sequence in which base "
                "classes are searched when calling a method. This is critical "
                "for understanding how Django CBVs and mixins work together.\n\n"
                "This demo creates sample view classes with multiple mixins "
                "and uses Python's __mro__ attribute to display the exact "
                "resolution chain. Run the code to see how Python resolves "
                "method calls across complex class hierarchies."
            ),
            code_snippet=(
                "# Method Resolution Order (MRO) Visualization\n"
                "# Shows how Python resolves methods in CBV class hierarchies\n\n"
                "# --- Base classes (simulating Django's view hierarchy) ---\n\n"
                "class View:\n"
                "    \"\"\"Base view class (like django.views.View).\"\"\"\n"
                "    def dispatch(self, request):\n"
                "        return 'View.dispatch'\n\n"
                "class TemplateResponseMixin:\n"
                "    \"\"\"Mixin that provides template rendering.\"\"\"\n"
                "    template_name = None\n"
                "    def render_to_response(self, context):\n"
                "        return f'Rendering {self.template_name}'\n\n"
                "class ContextMixin:\n"
                "    \"\"\"Mixin that provides get_context_data.\"\"\"\n"
                "    def get_context_data(self, **kwargs):\n"
                "        return kwargs\n\n"
                "class SingleObjectMixin(ContextMixin):\n"
                "    \"\"\"Mixin for views that operate on a single object.\"\"\"\n"
                "    model = None\n"
                "    def get_object(self):\n"
                "        return f'{self.model} instance'\n\n"
                "class MultipleObjectMixin(ContextMixin):\n"
                "    \"\"\"Mixin for views that operate on a queryset.\"\"\"\n"
                "    model = None\n"
                "    def get_queryset(self):\n"
                "        return f'{self.model} queryset'\n\n"
                "class FormMixin(ContextMixin):\n"
                "    \"\"\"Mixin for views that handle forms.\"\"\"\n"
                "    form_class = None\n"
                "    def get_form(self):\n"
                "        return f'{self.form_class} instance'\n\n"
                "# --- Generic views built from mixins ---\n\n"
                "class TemplateView(TemplateResponseMixin, ContextMixin, View):\n"
                "    \"\"\"A view that renders a template.\"\"\"\n"
                "    pass\n\n"
                "class DetailView(SingleObjectMixin, TemplateResponseMixin, View):\n"
                "    \"\"\"A view that displays a single object.\"\"\"\n"
                "    pass\n\n"
                "class ListView(MultipleObjectMixin, TemplateResponseMixin, View):\n"
                "    \"\"\"A view that displays a list of objects.\"\"\"\n"
                "    pass\n\n"
                "class CreateView(FormMixin, SingleObjectMixin, TemplateResponseMixin, View):\n"
                "    \"\"\"A view that displays a form and creates an object.\"\"\"\n"
                "    pass\n\n"
                "# --- Custom views with additional mixins ---\n\n"
                "class LoginRequiredMixin:\n"
                "    \"\"\"Mixin that requires authentication.\"\"\"\n"
                "    def dispatch(self, request):\n"
                "        return 'LoginRequiredMixin.dispatch -> ' + super().dispatch(request)\n\n"
                "class PermissionRequiredMixin:\n"
                "    \"\"\"Mixin that checks permissions.\"\"\"\n"
                "    def dispatch(self, request):\n"
                "        return 'PermissionRequiredMixin.dispatch -> ' + super().dispatch(request)\n\n"
                "class AuditMixin:\n"
                "    \"\"\"Custom mixin that logs actions.\"\"\"\n"
                "    def dispatch(self, request):\n"
                "        return 'AuditMixin.dispatch -> ' + super().dispatch(request)\n\n"
                "class ProtectedDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):\n"
                "    \"\"\"A detail view with auth and permission checks.\"\"\"\n"
                "    pass\n\n"
                "class AuditedCreateView(AuditMixin, LoginRequiredMixin, CreateView):\n"
                "    \"\"\"A create view with auditing and auth.\"\"\"\n"
                "    pass\n\n\n"
                "# ============================================================\n"
                "# VISUALIZE THE MRO\n"
                "# ============================================================\n\n"
                "def show_mro(cls):\n"
                "    print(f'\\n--- {cls.__name__} MRO ---')\n"
                "    for i, klass in enumerate(cls.__mro__):\n"
                "        indent = '  ' * i\n"
                "        marker = '\\u2192' if i > 0 else '\\u25cf'\n"
                "        doc = klass.__doc__ or ''\n"
                "        doc = doc.strip().split('.')[0] if doc else ''\n"
                "        print(f'{indent}{marker} {klass.__name__}  ({doc})')\n"
                "    print(f'  Total classes in chain: {len(cls.__mro__)}')\n\n\n"
                "print('=' * 60)\n"
                "print('METHOD RESOLUTION ORDER VISUALIZATION')\n"
                "print('=' * 60)\n\n"
                "# Simple generic views\n"
                "show_mro(TemplateView)\n"
                "show_mro(DetailView)\n"
                "show_mro(ListView)\n"
                "show_mro(CreateView)\n\n"
                "# Complex views with multiple mixins\n"
                "show_mro(ProtectedDetailView)\n"
                "show_mro(AuditedCreateView)\n\n"
                "# Demonstrate dispatch chain\n"
                "print('\\n' + '=' * 60)\n"
                "print('DISPATCH CHAIN DEMO')\n"
                "print('=' * 60)\n\n"
                "view = ProtectedDetailView()\n"
                "result = view.dispatch('fake-request')\n"
                "print(f'ProtectedDetailView.dispatch result:')\n"
                "print(f'  {result}')\n"
                "print()\n"
                "view2 = AuditedCreateView()\n"
                "result2 = view2.dispatch('fake-request')\n"
                "print(f'AuditedCreateView.dispatch result:')\n"
                "print(f'  {result2}')\n"
                "print()\n"
                "print('Notice how super() calls chain through the MRO,')\n"
                "print('executing each mixin\\'s dispatch in order.')"
            ),
        )

    # ------------------------------------------------------------------
    # 5. Built-in Mixins (code_example)
    # ------------------------------------------------------------------

    def _cbv_builtin_mixins(self, module):
        return ModuleContent(
            module=module,
            title="Built-in Mixins",
            content_type="code_example",
            order=5,
            content=(
                "Django provides several built-in mixins that add common "
                "functionality to your class-based views. Mixins are placed "
                "before the view class in the inheritance list so their methods "
                "take precedence.\n\n"
                "Key built-in mixins:\n"
                "\u2022 LoginRequiredMixin \u2014 Redirects unauthenticated users to the "
                "login page. Must be the leftmost parent class.\n"
                "\u2022 PermissionRequiredMixin \u2014 Checks that the user has specific "
                "permissions before allowing access.\n"
                "\u2022 FormMixin \u2014 Provides form handling (get_form, form_valid, "
                "form_invalid) to any view.\n"
                "\u2022 SingleObjectMixin \u2014 Adds get_object() and get_queryset() for "
                "views that work with a single model instance.\n"
                "\u2022 MultipleObjectMixin \u2014 Adds get_queryset() and pagination for "
                "views that display lists of objects."
            ),
            code_snippet=(
                "from django.contrib.auth.mixins import (\n"
                "    LoginRequiredMixin,\n"
                "    PermissionRequiredMixin,\n"
                "    UserPassesTestMixin,\n"
                ")\n"
                "from django.views.generic import ListView, DetailView, CreateView\n"
                "from django.views.generic.edit import FormMixin\n"
                "from .models import Article\n"
                "from .forms import CommentForm\n\n\n"
                "# LoginRequiredMixin - must be leftmost parent\n"
                "class ProtectedArticleList(LoginRequiredMixin, ListView):\n"
                "    model = Article\n"
                "    template_name = 'articles/list.html'\n"
                "    login_url = '/accounts/login/'  # redirect target\n"
                "    redirect_field_name = 'next'     # URL param for return path\n\n\n"
                "# PermissionRequiredMixin - check specific permissions\n"
                "class ArticleCreateView(PermissionRequiredMixin, CreateView):\n"
                "    model = Article\n"
                "    fields = ['title', 'content']\n"
                "    template_name = 'articles/form.html'\n"
                "    permission_required = 'articles.add_article'\n"
                "    # For multiple permissions:\n"
                "    # permission_required = ('articles.add_article', 'articles.change_article')\n\n\n"
                "# UserPassesTestMixin - custom test function\n"
                "class StaffOnlyView(UserPassesTestMixin, ListView):\n"
                "    model = Article\n"
                "    template_name = 'articles/staff_list.html'\n\n"
                "    def test_func(self):\n"
                "        return self.request.user.is_staff\n\n\n"
                "# FormMixin - add a form to a DetailView\n"
                "class ArticleWithCommentView(FormMixin, DetailView):\n"
                "    model = Article\n"
                "    template_name = 'articles/detail_with_comment.html'\n"
                "    form_class = CommentForm\n\n"
                "    def get_success_url(self):\n"
                "        return self.object.get_absolute_url()\n\n"
                "    def get_context_data(self, **kwargs):\n"
                "        context = super().get_context_data(**kwargs)\n"
                "        context['form'] = self.get_form()\n"
                "        return context\n\n"
                "    def post(self, request, *args, **kwargs):\n"
                "        self.object = self.get_object()\n"
                "        form = self.get_form()\n"
                "        if form.is_valid():\n"
                "            return self.form_valid(form)\n"
                "        return self.form_invalid(form)\n\n"
                "    def form_valid(self, form):\n"
                "        comment = form.save(commit=False)\n"
                "        comment.article = self.object\n"
                "        comment.author = self.request.user\n"
                "        comment.save()\n"
                "        return super().form_valid(form)"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Custom Mixins (code_example)
    # ------------------------------------------------------------------

    def _cbv_custom_mixins(self, module):
        return ModuleContent(
            module=module,
            title="Custom Mixins",
            content_type="code_example",
            order=6,
            content=(
                "Custom mixins let you extract shared view logic into reusable "
                "classes. A good mixin does one thing well and cooperates with "
                "other classes via super() calls.\n\n"
                "Rules for writing mixins:\n"
                "\u2022 Always call super() so the MRO chain is not broken.\n"
                "\u2022 Keep mixins focused on a single responsibility.\n"
                "\u2022 Place mixins to the left of the base view in the class definition.\n"
                "\u2022 Avoid __init__ in mixins when possible; use setup() or "
                "dispatch() instead.\n\n"
                "Below are four practical custom mixins you can use in your "
                "Django projects."
            ),
            code_snippet=(
                "from django.http import JsonResponse\n"
                "from django.utils import timezone\n"
                "from django.core.exceptions import PermissionDenied\n\n\n"
                "# 1. TimestampMixin - adds created/updated tracking to form views\n"
                "class TimestampMixin:\n"
                "    \"\"\"Automatically set created_by and updated_at on form save.\"\"\"\n\n"
                "    def form_valid(self, form):\n"
                "        obj = form.save(commit=False)\n"
                "        if not obj.pk:  # New object\n"
                "            obj.created_by = self.request.user\n"
                "        obj.updated_at = timezone.now()\n"
                "        obj.save()\n"
                "        return super().form_valid(form)\n\n\n"
                "# 2. AjaxResponseMixin - return JSON for AJAX requests\n"
                "class AjaxResponseMixin:\n"
                "    \"\"\"Return JSON instead of HTML for AJAX requests.\"\"\"\n\n"
                "    def dispatch(self, request, *args, **kwargs):\n"
                "        self.is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'\n"
                "        return super().dispatch(request, *args, **kwargs)\n\n"
                "    def render_to_response(self, context, **kwargs):\n"
                "        if self.is_ajax:\n"
                "            data = self.get_ajax_data(context)\n"
                "            return JsonResponse(data)\n"
                "        return super().render_to_response(context, **kwargs)\n\n"
                "    def get_ajax_data(self, context):\n"
                "        \"\"\"Override this to customize the JSON response.\"\"\"\n"
                "        return {'success': True}\n\n\n"
                "# 3. OwnerRequiredMixin - restrict access to object owners\n"
                "class OwnerRequiredMixin:\n"
                "    \"\"\"Only allow the owner of an object to access the view.\"\"\"\n"
                "    owner_field = 'author'  # field name on the model\n\n"
                "    def get_object(self, queryset=None):\n"
                "        obj = super().get_object(queryset)\n"
                "        owner = getattr(obj, self.owner_field)\n"
                "        if owner != self.request.user:\n"
                "            raise PermissionDenied('You do not own this object.')\n"
                "        return obj\n\n\n"
                "# 4. PaginationMixin - configurable pagination with context helpers\n"
                "class PaginationMixin:\n"
                "    \"\"\"Add pagination controls to any ListView.\"\"\"\n"
                "    paginate_by = 20\n\n"
                "    def get_context_data(self, **kwargs):\n"
                "        context = super().get_context_data(**kwargs)\n"
                "        page_obj = context.get('page_obj')\n"
                "        if page_obj:\n"
                "            context['page_range'] = self._get_page_range(page_obj)\n"
                "            context['has_other_pages'] = page_obj.has_other_pages()\n"
                "        return context\n\n"
                "    def _get_page_range(self, page_obj, window=3):\n"
                "        current = page_obj.number\n"
                "        total = page_obj.paginator.num_pages\n"
                "        start = max(1, current - window)\n"
                "        end = min(total, current + window) + 1\n"
                "        return range(start, end)\n\n\n"
                "# --- Using custom mixins together ---\n\n"
                "from django.views.generic import UpdateView, ListView\n"
                "from django.contrib.auth.mixins import LoginRequiredMixin\n\n\n"
                "class ArticleUpdateView(\n"
                "    LoginRequiredMixin,\n"
                "    OwnerRequiredMixin,\n"
                "    TimestampMixin,\n"
                "    AjaxResponseMixin,\n"
                "    UpdateView,\n"
                "):\n"
                "    \"\"\"Update an article: requires login, ownership, tracks timestamps,\n"
                "    and supports AJAX responses.\"\"\"\n"
                "    model = Article\n"
                "    fields = ['title', 'content']\n"
                "    template_name = 'articles/form.html'\n"
                "    owner_field = 'author'\n\n\n"
                "class ArticleListView(\n"
                "    PaginationMixin,\n"
                "    AjaxResponseMixin,\n"
                "    ListView,\n"
                "):\n"
                "    \"\"\"List articles with pagination and AJAX support.\"\"\"\n"
                "    model = Article\n"
                "    template_name = 'articles/list.html'\n"
                "    paginate_by = 15\n\n"
                "    def get_ajax_data(self, context):\n"
                "        return {\n"
                "            'articles': [\n"
                "                {'id': a.id, 'title': a.title}\n"
                "                for a in context['object_list']\n"
                "            ],\n"
                "            'has_next': context['page_obj'].has_next(),\n"
                "        }"
            ),
        )

    # ------------------------------------------------------------------
    # 7. Generic View Flowchart (explanation)
    # ------------------------------------------------------------------

    def _cbv_generic_view_flowchart(self, module):
        return ModuleContent(
            module=module,
            title="Generic View Flowchart",
            content_type="explanation",
            order=7,
            content=(
                "Understanding the order in which methods are called inside a "
                "generic view is essential for knowing where to hook in your "
                "customizations. Here is the request/response cycle for the most "
                "common generic views.\n\n"
                "ListView (GET request):\n"
                "1. setup(request, *args, **kwargs) \u2014 Store request and URL params.\n"
                "2. dispatch(request) \u2014 Route to get().\n"
                "3. get(request) \u2014 Orchestrates the response.\n"
                "4. get_queryset() \u2014 Return the queryset of objects to display. "
                "Override this to filter or annotate.\n"
                "5. get_context_data() \u2014 Build the template context. The queryset "
                "is available as object_list. Override to add extra context.\n"
                "6. render_to_response(context) \u2014 Render the template with context.\n\n"
                "DetailView (GET request):\n"
                "1. setup() \u2192 dispatch() \u2192 get()\n"
                "2. get_object() \u2014 Look up the object by pk or slug. Uses "
                "get_queryset() internally.\n"
                "3. get_context_data() \u2014 The object is available as self.object "
                "and in the context as object (or your context_object_name).\n"
                "4. render_to_response(context)\n\n"
                "CreateView (GET request):\n"
                "1. setup() \u2192 dispatch() \u2192 get()\n"
                "2. get_form_class() \u2014 Return the form class to use.\n"
                "3. get_form() \u2014 Instantiate the form (empty for GET).\n"
                "4. get_context_data() \u2014 Includes the form in context.\n"
                "5. render_to_response(context)\n\n"
                "CreateView (POST request):\n"
                "1. setup() \u2192 dispatch() \u2192 post()\n"
                "2. get_form_class() \u2192 get_form() \u2014 Instantiate with POST data.\n"
                "3. form.is_valid()?\n"
                "   \u2022 Yes \u2192 form_valid(form) \u2014 Save the object and redirect to "
                "success_url.\n"
                "   \u2022 No \u2192 form_invalid(form) \u2014 Re-render the form with errors.\n\n"
                "UpdateView follows the same pattern as CreateView but "
                "get_object() is called first to load the existing instance, and "
                "the form is pre-populated with the object's data.\n\n"
                "DeleteView (GET request):\n"
                "1. setup() \u2192 dispatch() \u2192 get()\n"
                "2. get_object() \u2014 Load the object to confirm deletion.\n"
                "3. render_to_response() \u2014 Show the confirmation template.\n\n"
                "DeleteView (POST request):\n"
                "1. setup() \u2192 dispatch() \u2192 post() \u2192 delete()\n"
                "2. get_object() \u2014 Load the object.\n"
                "3. object.delete() \u2014 Delete from the database.\n"
                "4. Redirect to success_url.\n\n"
                "Tip: When customizing a generic view, identify which method in "
                "the chain handles the behavior you want to change, and override "
                "only that method. Always call super() to preserve the rest of "
                "the chain."
            ),
        )

    # ------------------------------------------------------------------
    # 8. Advanced CBV Patterns (code_example)
    # ------------------------------------------------------------------

    def _cbv_advanced_patterns(self, module):
        return ModuleContent(
            module=module,
            title="Advanced CBV Patterns",
            content_type="code_example",
            order=8,
            content=(
                "Once you understand the generic view method chain, you can "
                "customize views in powerful ways. Below are four advanced "
                "patterns that come up frequently in real Django projects:\n\n"
                "\u2022 Overriding get_queryset for dynamic filtering based on the "
                "current user or URL parameters.\n"
                "\u2022 Overriding get_context_data to inject extra data into the "
                "template context.\n"
                "\u2022 Customizing form_valid and form_invalid for post-save logic "
                "and error handling.\n"
                "\u2022 Handling multiple forms in a single view."
            ),
            code_snippet=(
                "from django.views.generic import ListView, CreateView, UpdateView\n"
                "from django.views.generic.base import TemplateView\n"
                "from django.contrib.auth.mixins import LoginRequiredMixin\n"
                "from django.urls import reverse_lazy\n"
                "from django.contrib import messages\n"
                "from django.db.models import Count, Q\n"
                "from .models import Article, Category\n"
                "from .forms import ArticleForm, TagForm\n\n\n"
                "# 1. Dynamic filtering with get_queryset\n"
                "class UserArticleListView(LoginRequiredMixin, ListView):\n"
                "    model = Article\n"
                "    template_name = 'articles/my_articles.html'\n"
                "    context_object_name = 'articles'\n"
                "    paginate_by = 10\n\n"
                "    def get_queryset(self):\n"
                "        qs = super().get_queryset().filter(author=self.request.user)\n\n"
                "        # Filter by status from URL query param\n"
                "        status = self.request.GET.get('status')\n"
                "        if status in ('draft', 'published'):\n"
                "            qs = qs.filter(status=status)\n\n"
                "        # Search by title\n"
                "        search = self.request.GET.get('q')\n"
                "        if search:\n"
                "            qs = qs.filter(\n"
                "                Q(title__icontains=search) | Q(content__icontains=search)\n"
                "            )\n\n"
                "        return qs.select_related('category').annotate(\n"
                "            comment_count=Count('comments')\n"
                "        )\n\n\n"
                "# 2. Extra context with get_context_data\n"
                "class ArticleDashboardView(LoginRequiredMixin, ListView):\n"
                "    model = Article\n"
                "    template_name = 'articles/dashboard.html'\n"
                "    context_object_name = 'articles'\n\n"
                "    def get_queryset(self):\n"
                "        return Article.objects.filter(author=self.request.user)\n\n"
                "    def get_context_data(self, **kwargs):\n"
                "        context = super().get_context_data(**kwargs)\n"
                "        user_articles = self.get_queryset()\n"
                "        context['total_articles'] = user_articles.count()\n"
                "        context['published_count'] = user_articles.filter(status='published').count()\n"
                "        context['draft_count'] = user_articles.filter(status='draft').count()\n"
                "        context['categories'] = Category.objects.annotate(\n"
                "            article_count=Count('articles', filter=Q(articles__author=self.request.user))\n"
                "        )\n"
                "        return context\n\n\n"
                "# 3. Custom form_valid / form_invalid\n"
                "class ArticleCreateView(LoginRequiredMixin, CreateView):\n"
                "    model = Article\n"
                "    form_class = ArticleForm\n"
                "    template_name = 'articles/form.html'\n"
                "    success_url = reverse_lazy('article-list')\n\n"
                "    def form_valid(self, form):\n"
                "        # Set the author before saving\n"
                "        form.instance.author = self.request.user\n"
                "        # Add a success message\n"
                "        messages.success(self.request, 'Article created successfully!')\n"
                "        return super().form_valid(form)\n\n"
                "    def form_invalid(self, form):\n"
                "        # Add an error message\n"
                "        messages.error(self.request, 'Please fix the errors below.')\n"
                "        return super().form_invalid(form)\n\n\n"
                "# 4. Multiple forms in one view\n"
                "class ArticleWithTagsView(LoginRequiredMixin, TemplateView):\n"
                "    template_name = 'articles/article_with_tags.html'\n\n"
                "    def get_context_data(self, **kwargs):\n"
                "        context = super().get_context_data(**kwargs)\n"
                "        context['article_form'] = kwargs.get('article_form', ArticleForm())\n"
                "        context['tag_form'] = kwargs.get('tag_form', TagForm())\n"
                "        return context\n\n"
                "    def post(self, request, *args, **kwargs):\n"
                "        article_form = ArticleForm(request.POST)\n"
                "        tag_form = TagForm(request.POST)\n\n"
                "        if article_form.is_valid() and tag_form.is_valid():\n"
                "            article = article_form.save(commit=False)\n"
                "            article.author = request.user\n"
                "            article.save()\n"
                "            tag = tag_form.save()\n"
                "            article.tags.add(tag)\n"
                "            messages.success(request, 'Article and tag created!')\n"
                "            return redirect('article-detail', slug=article.slug)\n\n"
                "        # Re-render with errors\n"
                "        return self.render_to_response(\n"
                "            self.get_context_data(\n"
                "                article_form=article_form,\n"
                "                tag_form=tag_form,\n"
                "            )\n"
                "        )"
            ),
        )

    # ==================================================================
    # REST API with Django REST Framework module (6.4)
    # ==================================================================

    def _seed_api_module(self):
        self.stdout.write("Seeding REST API module...")

        category, created = Category.objects.get_or_create(
            slug="api",
            defaults={
                "name": "API",
                "icon": "code-bracket",
                "description": "Learn how to build REST APIs with Django REST Framework.",
                "order": 7,
            },
        )
        self.stdout.write(
            f"  Category 'API': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="rest-api",
            defaults={
                "title": "REST API with Django REST Framework",
                "description": (
                    "Learn how to build powerful REST APIs using Django REST "
                    "Framework. Covers serializers, viewsets, routers, "
                    "authentication, permissions, throttling, and pagination."
                ),
                "category": category,
                "difficulty": "intermediate",
                "order": 4,
                "estimated_time": 55,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'REST API with DRF': "
            f"{'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="class-based-views").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Class-Based Views")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_api_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_api_sections(self, module):
        return [
            self._api_what_is_drf(module),
            self._api_serializers(module),
            self._api_explorer_demo(module),
            self._api_viewsets_and_routers(module),
            self._api_authentication(module),
            self._api_permissions(module),
            self._api_permissions_demo(module),
            self._api_throttling_and_pagination(module),
        ]

    # ------------------------------------------------------------------
    # 1. What is Django REST Framework? (explanation)
    # ------------------------------------------------------------------

    def _api_what_is_drf(self, module):
        return ModuleContent(
            module=module,
            title="What is Django REST Framework?",
            content_type="explanation",
            order=1,
            content=(
                "Django REST Framework (DRF) is a powerful toolkit for building "
                "Web APIs in Django. It sits on top of Django and provides a set "
                "of abstractions that make it straightforward to turn your models "
                "and business logic into a fully featured RESTful API.\n\n"
                "REST Principles\n\n"
                "REST (Representational State Transfer) is an architectural style "
                "for designing networked applications. The key principles are:\n\n"
                "Resources \u2014 Everything is a resource identified by a URL. For "
                "example, /api/articles/ represents the collection of articles, "
                "and /api/articles/42/ represents a single article.\n\n"
                "HTTP Methods \u2014 Standard HTTP verbs map to CRUD operations: "
                "GET reads data, POST creates new resources, PUT/PATCH updates "
                "existing resources, and DELETE removes them.\n\n"
                "Stateless \u2014 Each request contains all the information needed "
                "to process it. The server does not store client session state "
                "between requests.\n\n"
                "Representations \u2014 Resources can be represented in different "
                "formats (JSON, XML, HTML). DRF defaults to JSON.\n\n"
                "Core DRF Components\n\n"
                "Serializers \u2014 Convert complex data types like Django model "
                "instances into Python native datatypes that can be rendered "
                "into JSON. They also handle deserialization, converting parsed "
                "data back into complex types after validating the incoming data.\n\n"
                "ViewSets \u2014 Combine the logic for a set of related views into "
                "a single class. A ModelViewSet provides create, retrieve, "
                "update, partial_update, destroy, and list actions out of the "
                "box. ViewSets extend Django\u2019s class-based views with API-specific "
                "behaviour like content negotiation and authentication.\n\n"
                "Routers \u2014 Automatically generate URL patterns for your ViewSets. "
                "A DefaultRouter inspects the ViewSet and creates the standard "
                "REST URLs (list, detail, and any custom actions).\n\n"
                "Authentication \u2014 DRF supports multiple authentication schemes "
                "including session-based, token-based, and JWT. You can combine "
                "multiple schemes and create custom backends.\n\n"
                "Permissions \u2014 Control who can access your API endpoints. DRF "
                "ships with IsAuthenticated, IsAdminUser, and "
                "IsAuthenticatedOrReadOnly, and you can write custom permission "
                "classes for fine-grained access control.\n\n"
                "How DRF Extends Django\u2019s CBVs\n\n"
                "DRF\u2019s APIView inherits from Django\u2019s View and adds request "
                "parsing, response rendering, authentication, and permission "
                "checks. GenericAPIView adds queryset and serializer handling. "
                "ViewSets build on GenericAPIView and add action routing. If you "
                "understand Django\u2019s class-based views, DRF\u2019s architecture will "
                "feel familiar \u2014 it follows the same patterns of inheritance and "
                "mixin composition."
            ),
        )

    # ------------------------------------------------------------------
    # 2. Serializers (code_example)
    # ------------------------------------------------------------------

    def _api_serializers(self, module):
        return ModuleContent(
            module=module,
            title="Serializers",
            content_type="code_example",
            order=2,
            content=(
                "Serializers are the bridge between your Django models and the "
                "JSON that your API sends and receives. DRF provides several "
                "serializer types:\n\n"
                "Serializer \u2014 The base class where you define each field "
                "explicitly, similar to Django\u2019s Form class.\n\n"
                "ModelSerializer \u2014 Automatically generates fields from a model, "
                "similar to ModelForm. It also creates default create() and "
                "update() methods.\n\n"
                "Nested Serializers \u2014 Represent related objects inline. A "
                "BookSerializer can include an AuthorSerializer to embed the "
                "author data directly in the book response.\n\n"
                "SerializerMethodField \u2014 A read-only field whose value is "
                "computed by calling a method on the serializer. Useful for "
                "derived data like full names or computed counts.\n\n"
                "Validation \u2014 Serializers support field-level validation via "
                "validate_<field> methods and object-level validation via the "
                "validate() method, just like Django forms."
            ),
            code_snippet=(
                "from rest_framework import serializers\n\n\n"
                "# 1. Basic Serializer (explicit fields)\n"
                "class ArticleSerializer(serializers.Serializer):\n"
                "    id = serializers.IntegerField(read_only=True)\n"
                "    title = serializers.CharField(max_length=200)\n"
                "    content = serializers.CharField()\n"
                "    published = serializers.BooleanField(default=False)\n"
                "    created_at = serializers.DateTimeField(read_only=True)\n\n"
                "    def create(self, validated_data):\n"
                "        return Article.objects.create(**validated_data)\n\n"
                "    def update(self, instance, validated_data):\n"
                "        for attr, value in validated_data.items():\n"
                "            setattr(instance, attr, value)\n"
                "        instance.save()\n"
                "        return instance\n\n\n"
                "# 2. ModelSerializer (auto-generated fields)\n"
                "class ArticleModelSerializer(serializers.ModelSerializer):\n"
                "    class Meta:\n"
                "        model = Article\n"
                "        fields = ['id', 'title', 'content', 'author',\n"
                "                  'category', 'published', 'created_at']\n"
                "        read_only_fields = ['created_at']\n\n\n"
                "# 3. Nested Serializers\n"
                "class AuthorSerializer(serializers.ModelSerializer):\n"
                "    class Meta:\n"
                "        model = User\n"
                "        fields = ['id', 'username', 'email']\n\n\n"
                "class ArticleDetailSerializer(serializers.ModelSerializer):\n"
                "    author = AuthorSerializer(read_only=True)\n"
                "    category_name = serializers.CharField(\n"
                "        source='category.name', read_only=True\n"
                "    )\n\n"
                "    class Meta:\n"
                "        model = Article\n"
                "        fields = ['id', 'title', 'content', 'author',\n"
                "                  'category_name', 'published', 'created_at']\n\n\n"
                "# 4. SerializerMethodField\n"
                "class ArticleStatsSerializer(serializers.ModelSerializer):\n"
                "    word_count = serializers.SerializerMethodField()\n"
                "    reading_time = serializers.SerializerMethodField()\n"
                "    comment_count = serializers.SerializerMethodField()\n\n"
                "    class Meta:\n"
                "        model = Article\n"
                "        fields = ['id', 'title', 'word_count',\n"
                "                  'reading_time', 'comment_count']\n\n"
                "    def get_word_count(self, obj):\n"
                "        return len(obj.content.split())\n\n"
                "    def get_reading_time(self, obj):\n"
                "        words = len(obj.content.split())\n"
                "        return max(1, round(words / 200))  # ~200 wpm\n\n"
                "    def get_comment_count(self, obj):\n"
                "        return obj.comments.count()\n\n\n"
                "# 5. Validation\n"
                "class ArticleCreateSerializer(serializers.ModelSerializer):\n"
                "    class Meta:\n"
                "        model = Article\n"
                "        fields = ['title', 'content', 'category', 'published']\n\n"
                "    # Field-level validation\n"
                "    def validate_title(self, value):\n"
                "        if len(value) < 5:\n"
                "            raise serializers.ValidationError(\n"
                "                'Title must be at least 5 characters.'\n"
                "            )\n"
                "        return value\n\n"
                "    # Object-level validation\n"
                "    def validate(self, data):\n"
                "        if data.get('published') and len(data.get('content', '')) < 100:\n"
                "            raise serializers.ValidationError(\n"
                "                'Published articles must have at least 100 characters.'\n"
                "            )\n"
                "        return data"
            ),
        )

    # ------------------------------------------------------------------
    # 3. Interactive API Explorer (demo)
    # ------------------------------------------------------------------

    def _api_explorer_demo(self, module):
        return ModuleContent(
            module=module,
            title="Interactive API Explorer",
            content_type="demo",
            order=3,
            content=(
                "Explore how a REST API works! This demo simulates a DRF-style "
                "API server with a Router, ViewSet, and Serializer. Send GET, "
                "POST, PUT, and DELETE requests and see the formatted JSON "
                "responses with status codes and headers.\n\n"
                "Try different endpoints and HTTP methods to see how a "
                "RESTful API handles CRUD operations."
            ),
            code_snippet=(
                "# REST API Server Simulator\n"
                "# Simulates DRF-style request/response cycle in plain Python\n\n"
                "import json\n"
                "from datetime import datetime\n\n\n"
                "# --- Serializer simulation ---\n"
                "class Serializer:\n"
                "    fields = []\n"
                "    read_only = []\n\n"
                "    def __init__(self, instance=None, data=None, many=False):\n"
                "        self.instance = instance\n"
                "        self._data = data\n"
                "        self.many = many\n"
                "        self.errors = {}\n\n"
                "    def is_valid(self):\n"
                "        self.errors = {}\n"
                "        if self._data is None:\n"
                "            self.errors['non_field_errors'] = ['No data provided.']\n"
                "            return False\n"
                "        for f in self.fields:\n"
                "            if f not in self.read_only and f not in self._data:\n"
                "                self.errors[f] = ['This field is required.']\n"
                "        return len(self.errors) == 0\n\n"
                "    @property\n"
                "    def validated_data(self):\n"
                "        return {k: v for k, v in self._data.items()\n"
                "                if k in self.fields and k not in self.read_only}\n\n"
                "    @property\n"
                "    def data(self):\n"
                "        if self.many:\n"
                "            return [self._serialize(item) for item in self.instance]\n"
                "        return self._serialize(self.instance)\n\n"
                "    def _serialize(self, obj):\n"
                "        return {f: obj.get(f) for f in self.fields if f in obj}\n\n\n"
                "class BookSerializer(Serializer):\n"
                "    fields = ['id', 'title', 'author', 'year', 'genre', 'created_at']\n"
                "    read_only = ['id', 'created_at']\n\n\n"
                "# --- In-memory database ---\n"
                "DB = {\n"
                "    1: {'id': 1, 'title': 'Django for Beginners',\n"
                "        'author': 'William Vincent', 'year': 2023,\n"
                "        'genre': 'Programming',\n"
                "        'created_at': '2024-01-15T10:30:00Z'},\n"
                "    2: {'id': 2, 'title': 'Two Scoops of Django',\n"
                "        'author': 'Feldroy', 'year': 2022,\n"
                "        'genre': 'Programming',\n"
                "        'created_at': '2024-02-20T14:00:00Z'},\n"
                "    3: {'id': 3, 'title': 'REST APIs with Django',\n"
                "        'author': 'William Vincent', 'year': 2022,\n"
                "        'genre': 'Programming',\n"
                "        'created_at': '2024-03-10T09:15:00Z'},\n"
                "}\n"
                "NEXT_ID = 4\n\n\n"
                "# --- ViewSet simulation ---\n"
                "class BookViewSet:\n"
                "    serializer_class = BookSerializer\n\n"
                "    def list(self):\n"
                "        serializer = self.serializer_class(\n"
                "            instance=list(DB.values()), many=True\n"
                "        )\n"
                "        return 200, serializer.data\n\n"
                "    def retrieve(self, pk):\n"
                "        if pk not in DB:\n"
                "            return 404, {'detail': 'Not found.'}\n"
                "        serializer = self.serializer_class(instance=DB[pk])\n"
                "        return 200, serializer.data\n\n"
                "    def create(self, data):\n"
                "        global NEXT_ID\n"
                "        serializer = self.serializer_class(data=data)\n"
                "        if not serializer.is_valid():\n"
                "            return 400, serializer.errors\n"
                "        record = serializer.validated_data.copy()\n"
                "        record['id'] = NEXT_ID\n"
                "        record['created_at'] = datetime.now().isoformat() + 'Z'\n"
                "        DB[NEXT_ID] = record\n"
                "        NEXT_ID += 1\n"
                "        return 201, record\n\n"
                "    def update(self, pk, data):\n"
                "        if pk not in DB:\n"
                "            return 404, {'detail': 'Not found.'}\n"
                "        serializer = self.serializer_class(data=data)\n"
                "        if not serializer.is_valid():\n"
                "            return 400, serializer.errors\n"
                "        DB[pk].update(serializer.validated_data)\n"
                "        return 200, DB[pk]\n\n"
                "    def destroy(self, pk):\n"
                "        if pk not in DB:\n"
                "            return 404, {'detail': 'Not found.'}\n"
                "        del DB[pk]\n"
                "        return 204, None\n\n\n"
                "# --- Router simulation ---\n"
                "class Router:\n"
                "    def __init__(self):\n"
                "        self.registry = {}\n\n"
                "    def register(self, prefix, viewset_class):\n"
                "        self.registry[prefix] = viewset_class()\n\n"
                "    def resolve(self, method, path):\n"
                "        parts = path.strip('/').split('/')\n"
                "        prefix = parts[0] if parts else ''\n"
                "        pk = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else None\n"
                "        viewset = self.registry.get(prefix)\n"
                "        if not viewset:\n"
                "            return 404, {'detail': f'No route for /{prefix}/.'}\n"
                "        return prefix, viewset, pk\n\n\n"
                "# --- API request processor ---\n"
                "def api_request(method, path, data=None):\n"
                "    result = router.resolve(method, path)\n"
                "    if isinstance(result[1], dict):\n"
                "        return format_response(method, path, result[0], result[1])\n"
                "    prefix, viewset, pk = result\n\n"
                "    if method == 'GET' and pk is None:\n"
                "        status, body = viewset.list()\n"
                "    elif method == 'GET' and pk is not None:\n"
                "        status, body = viewset.retrieve(pk)\n"
                "    elif method == 'POST':\n"
                "        status, body = viewset.create(data)\n"
                "    elif method == 'PUT' and pk is not None:\n"
                "        status, body = viewset.update(pk, data)\n"
                "    elif method == 'DELETE' and pk is not None:\n"
                "        status, body = viewset.destroy(pk)\n"
                "    else:\n"
                "        status, body = 405, {'detail': 'Method not allowed.'}\n"
                "    return format_response(method, path, status, body)\n\n\n"
                "STATUS_TEXT = {\n"
                "    200: 'OK', 201: 'Created', 204: 'No Content',\n"
                "    400: 'Bad Request', 404: 'Not Found', 405: 'Method Not Allowed',\n"
                "}\n\n\n"
                "def format_response(method, path, status, body):\n"
                "    lines = []\n"
                "    lines.append(f'{method} /api/{path}')\n"
                "    lines.append(f'HTTP/1.1 {status} {STATUS_TEXT.get(status, \"\")}')\n"
                "    lines.append('Content-Type: application/json')\n"
                "    lines.append('Allow: GET, POST, PUT, DELETE')\n"
                "    lines.append('')\n"
                "    if body is not None:\n"
                "        lines.append(json.dumps(body, indent=2))\n"
                "    else:\n"
                "        lines.append('(no content)')\n"
                "    return '\\n'.join(lines)\n\n\n"
                "# --- Set up router ---\n"
                "router = Router()\n"
                "router.register('books', BookViewSet)\n\n"
                "# --- Run demo requests ---\n"
                "print('=' * 55)\n"
                "print('  REST API Explorer')\n"
                "print('=' * 55)\n\n"
                "print('--- 1. GET /api/books/ (list all) ---')\n"
                "print(api_request('GET', 'books/'))\n\n"
                "print('\\n--- 2. GET /api/books/1/ (retrieve) ---')\n"
                "print(api_request('GET', 'books/1/'))\n\n"
                "print('\\n--- 3. POST /api/books/ (create) ---')\n"
                "print(api_request('POST', 'books/', {\n"
                "    'title': 'Fluent Python',\n"
                "    'author': 'Luciano Ramalho',\n"
                "    'year': 2022,\n"
                "    'genre': 'Programming',\n"
                "}))\n\n"
                "print('\\n--- 4. PUT /api/books/1/ (update) ---')\n"
                "print(api_request('PUT', 'books/1/', {\n"
                "    'title': 'Django for Beginners (4th Ed)',\n"
                "    'author': 'William Vincent',\n"
                "    'year': 2024,\n"
                "    'genre': 'Programming',\n"
                "}))\n\n"
                "print('\\n--- 5. DELETE /api/books/3/ (destroy) ---')\n"
                "print(api_request('DELETE', 'books/3/'))\n\n"
                "print('\\n--- 6. GET /api/books/ (list after changes) ---')\n"
                "print(api_request('GET', 'books/'))\n\n"
                "print('\\n--- 7. POST /api/books/ (validation error) ---')\n"
                "print(api_request('POST', 'books/', {'title': 'Incomplete'}))\n\n"
                "print('\\n--- 8. GET /api/books/999/ (not found) ---')\n"
                "print(api_request('GET', 'books/999/'))"
            ),
        )

    # ------------------------------------------------------------------
    # 4. ViewSets and Routers (code_example)
    # ------------------------------------------------------------------

    def _api_viewsets_and_routers(self, module):
        return ModuleContent(
            module=module,
            title="ViewSets and Routers",
            content_type="code_example",
            order=4,
            content=(
                "ViewSets combine the logic for related views into a single "
                "class. Instead of writing separate views for list, create, "
                "retrieve, update, and delete, a ViewSet handles all of them.\n\n"
                "ModelViewSet \u2014 Provides all CRUD actions automatically. Just "
                "set the queryset and serializer_class attributes.\n\n"
                "ReadOnlyModelViewSet \u2014 Only provides list and retrieve actions. "
                "Useful for resources that should not be modified via the API.\n\n"
                "Custom Actions \u2014 Use the @action decorator to add extra "
                "endpoints beyond the standard CRUD operations. For example, "
                "a publish action on an ArticleViewSet.\n\n"
                "Routers \u2014 Automatically generate URL patterns from ViewSets. "
                "DefaultRouter creates a browsable API root and standard REST "
                "URLs. SimpleRouter does the same without the API root."
            ),
            code_snippet=(
                "from rest_framework import viewsets, status\n"
                "from rest_framework.decorators import action\n"
                "from rest_framework.response import Response\n"
                "from rest_framework.routers import DefaultRouter\n"
                "from django.urls import path, include\n\n\n"
                "# 1. ModelViewSet (full CRUD)\n"
                "class ArticleViewSet(viewsets.ModelViewSet):\n"
                "    queryset = Article.objects.all()\n"
                "    serializer_class = ArticleSerializer\n"
                "    lookup_field = 'slug'\n\n"
                "    def get_queryset(self):\n"
                "        qs = super().get_queryset()\n"
                "        category = self.request.query_params.get('category')\n"
                "        if category:\n"
                "            qs = qs.filter(category__slug=category)\n"
                "        return qs\n\n"
                "    def perform_create(self, serializer):\n"
                "        serializer.save(author=self.request.user)\n\n"
                "    # Custom action: POST /api/articles/{slug}/publish/\n"
                "    @action(detail=True, methods=['post'])\n"
                "    def publish(self, request, slug=None):\n"
                "        article = self.get_object()\n"
                "        article.published = True\n"
                "        article.save()\n"
                "        return Response({'status': 'published'})\n\n"
                "    # Custom action: GET /api/articles/recent/\n"
                "    @action(detail=False, methods=['get'])\n"
                "    def recent(self, request):\n"
                "        recent = self.get_queryset().order_by('-created_at')[:5]\n"
                "        serializer = self.get_serializer(recent, many=True)\n"
                "        return Response(serializer.data)\n\n\n"
                "# 2. ReadOnlyModelViewSet (list + retrieve only)\n"
                "class CategoryViewSet(viewsets.ReadOnlyModelViewSet):\n"
                "    queryset = Category.objects.all()\n"
                "    serializer_class = CategorySerializer\n"
                "    lookup_field = 'slug'\n\n"
                "    # Custom action: GET /api/categories/{slug}/articles/\n"
                "    @action(detail=True, methods=['get'])\n"
                "    def articles(self, request, slug=None):\n"
                "        category = self.get_object()\n"
                "        articles = Article.objects.filter(category=category)\n"
                "        serializer = ArticleSerializer(articles, many=True)\n"
                "        return Response(serializer.data)\n\n\n"
                "# 3. Router configuration\n"
                "router = DefaultRouter()\n"
                "router.register('articles', ArticleViewSet, basename='article')\n"
                "router.register('categories', CategoryViewSet, basename='category')\n\n"
                "# Generated URLs:\n"
                "# GET/POST       /api/articles/\n"
                "# GET/PUT/DELETE  /api/articles/{slug}/\n"
                "# POST           /api/articles/{slug}/publish/\n"
                "# GET            /api/articles/recent/\n"
                "# GET            /api/categories/\n"
                "# GET            /api/categories/{slug}/\n"
                "# GET            /api/categories/{slug}/articles/\n\n"
                "urlpatterns = [\n"
                "    path('api/', include(router.urls)),\n"
                "]"
            ),
        )

    # ------------------------------------------------------------------
    # 5. API Authentication (code_example)
    # ------------------------------------------------------------------

    def _api_authentication(self, module):
        return ModuleContent(
            module=module,
            title="API Authentication",
            content_type="code_example",
            order=5,
            content=(
                "DRF supports several authentication schemes out of the box "
                "and makes it easy to create custom ones.\n\n"
                "SessionAuthentication \u2014 Uses Django\u2019s session framework. The "
                "client authenticates via the standard login page and the "
                "session cookie is sent with each API request. Best for "
                "browser-based API consumers.\n\n"
                "TokenAuthentication \u2014 Each user gets a unique token stored in "
                "the database. The client sends the token in the Authorization "
                "header. Simple and stateless from the client\u2019s perspective.\n\n"
                "JWT (JSON Web Tokens) \u2014 Tokens are self-contained and carry "
                "user information in a signed payload. No database lookup is "
                "needed to verify the token. Commonly used with "
                "djangorestframework-simplejwt.\n\n"
                "Custom Authentication \u2014 Subclass BaseAuthentication and "
                "implement the authenticate() method to support any scheme "
                "you need (API keys, OAuth, etc.)."
            ),
            code_snippet=(
                "# --- settings.py ---\n"
                "REST_FRAMEWORK = {\n"
                "    'DEFAULT_AUTHENTICATION_CLASSES': [\n"
                "        'rest_framework.authentication.SessionAuthentication',\n"
                "        'rest_framework.authentication.TokenAuthentication',\n"
                "    ],\n"
                "}\n\n"
                "# Add to INSTALLED_APPS:\n"
                "# 'rest_framework.authtoken',\n"
                "# Then run: python manage.py migrate\n\n\n"
                "# --- 1. SessionAuthentication (default for browsable API) ---\n"
                "# No extra setup needed. Uses Django's session cookie.\n"
                "# Client must include CSRF token for unsafe methods.\n\n\n"
                "# --- 2. TokenAuthentication ---\n"
                "from rest_framework.authtoken.models import Token\n\n"
                "# Create a token for a user\n"
                "# token = Token.objects.create(user=user)\n"
                "# print(token.key)  # e.g. '9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b'\n\n"
                "# Client sends:\n"
                "# Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b\n\n\n"
                "# --- 3. JWT Authentication (using simplejwt) ---\n"
                "# pip install djangorestframework-simplejwt\n\n"
                "from rest_framework_simplejwt.views import (\n"
                "    TokenObtainPairView,\n"
                "    TokenRefreshView,\n"
                ")\n"
                "from django.urls import path\n\n"
                "# Add to settings:\n"
                "# REST_FRAMEWORK = {\n"
                "#     'DEFAULT_AUTHENTICATION_CLASSES': [\n"
                "#         'rest_framework_simplejwt.authentication.JWTAuthentication',\n"
                "#     ],\n"
                "# }\n\n"
                "urlpatterns = [\n"
                "    # POST {username, password} -> {access, refresh}\n"
                "    path('api/token/', TokenObtainPairView.as_view()),\n"
                "    # POST {refresh} -> {access}\n"
                "    path('api/token/refresh/', TokenRefreshView.as_view()),\n"
                "]\n\n"
                "# Client sends:\n"
                "# Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOi...\n\n\n"
                "# --- 4. Custom Authentication ---\n"
                "from rest_framework.authentication import BaseAuthentication\n"
                "from rest_framework.exceptions import AuthenticationFailed\n\n\n"
                "class APIKeyAuthentication(BaseAuthentication):\n"
                "    \"\"\"Authenticate via X-API-Key header.\"\"\"\n\n"
                "    def authenticate(self, request):\n"
                "        api_key = request.META.get('HTTP_X_API_KEY')\n"
                "        if not api_key:\n"
                "            return None  # Let other backends try\n\n"
                "        try:\n"
                "            key_obj = APIKey.objects.select_related('user').get(\n"
                "                key=api_key, is_active=True\n"
                "            )\n"
                "        except APIKey.DoesNotExist:\n"
                "            raise AuthenticationFailed('Invalid API key.')\n\n"
                "        return (key_obj.user, key_obj)\n\n"
                "    def authenticate_header(self, request):\n"
                "        return 'X-API-Key'"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Permissions (code_example)
    # ------------------------------------------------------------------

    def _api_permissions(self, module):
        return ModuleContent(
            module=module,
            title="Permissions",
            content_type="code_example",
            order=6,
            content=(
                "Permissions determine whether a request should be granted or "
                "denied access. DRF checks permissions after authentication, "
                "so you always know who the user is before deciding what they "
                "can do.\n\n"
                "Built-in permission classes:\n\n"
                "IsAuthenticated \u2014 Denies access to unauthenticated users.\n\n"
                "IsAdminUser \u2014 Only allows users with is_staff=True.\n\n"
                "IsAuthenticatedOrReadOnly \u2014 Authenticated users get full "
                "access; anonymous users can only use safe methods (GET, HEAD, "
                "OPTIONS).\n\n"
                "Custom Permissions \u2014 Subclass BasePermission and implement "
                "has_permission() for view-level checks or "
                "has_object_permission() for object-level checks.\n\n"
                "Object-Level Permissions \u2014 Check whether a user can act on a "
                "specific object. For example, only the author of an article "
                "can edit or delete it."
            ),
            code_snippet=(
                "from rest_framework.permissions import (\n"
                "    BasePermission,\n"
                "    IsAuthenticated,\n"
                "    IsAdminUser,\n"
                "    IsAuthenticatedOrReadOnly,\n"
                "    SAFE_METHODS,\n"
                ")\n\n\n"
                "# 1. Using built-in permissions on a ViewSet\n"
                "class ArticleViewSet(viewsets.ModelViewSet):\n"
                "    queryset = Article.objects.all()\n"
                "    serializer_class = ArticleSerializer\n\n"
                "    # Anyone can read, only authenticated users can write\n"
                "    permission_classes = [IsAuthenticatedOrReadOnly]\n\n\n"
                "# 2. Custom permission: only the author can edit\n"
                "class IsAuthorOrReadOnly(BasePermission):\n"
                "    \"\"\"Allow authors to edit their own objects.\"\"\"\n\n"
                "    def has_object_permission(self, request, view, obj):\n"
                "        # Read permissions for any request\n"
                "        if request.method in SAFE_METHODS:\n"
                "            return True\n"
                "        # Write permissions only for the author\n"
                "        return obj.author == request.user\n\n\n"
                "class ArticleDetailViewSet(viewsets.ModelViewSet):\n"
                "    queryset = Article.objects.all()\n"
                "    serializer_class = ArticleSerializer\n"
                "    permission_classes = [IsAuthenticated, IsAuthorOrReadOnly]\n\n\n"
                "# 3. Custom permission: role-based access\n"
                "class IsEditorOrAdmin(BasePermission):\n"
                "    \"\"\"Allow editors and admins to modify content.\"\"\"\n\n"
                "    def has_permission(self, request, view):\n"
                "        if request.method in SAFE_METHODS:\n"
                "            return True\n"
                "        return (\n"
                "            request.user.is_authenticated\n"
                "            and (\n"
                "                request.user.is_staff\n"
                "                or request.user.groups.filter(name='editors').exists()\n"
                "            )\n"
                "        )\n\n\n"
                "# 4. Per-action permissions\n"
                "class ArticlePermViewSet(viewsets.ModelViewSet):\n"
                "    queryset = Article.objects.all()\n"
                "    serializer_class = ArticleSerializer\n\n"
                "    def get_permissions(self):\n"
                "        if self.action in ('list', 'retrieve'):\n"
                "            return [IsAuthenticatedOrReadOnly()]\n"
                "        if self.action == 'create':\n"
                "            return [IsAuthenticated()]\n"
                "        # update, partial_update, destroy\n"
                "        return [IsAuthenticated(), IsAuthorOrReadOnly()]\n\n\n"
                "# 5. Object-level permission with custom queryset\n"
                "class OwnArticlesViewSet(viewsets.ModelViewSet):\n"
                "    serializer_class = ArticleSerializer\n"
                "    permission_classes = [IsAuthenticated]\n\n"
                "    def get_queryset(self):\n"
                "        # Users only see their own articles\n"
                "        return Article.objects.filter(author=self.request.user)"
            ),
        )

    # ------------------------------------------------------------------
    # 7. API Explorer Demo (demo) - Auth & Permissions
    # ------------------------------------------------------------------

    def _api_permissions_demo(self, module):
        return ModuleContent(
            module=module,
            title="API Explorer Demo",
            content_type="demo",
            order=7,
            content=(
                "See how authentication and permissions work together! This "
                "demo simulates API requests with different auth tokens and "
                "permission levels. Watch how the same endpoint returns "
                "different responses depending on who is making the request."
            ),
            code_snippet=(
                "# API Authentication & Permissions Simulator\n"
                "# Shows how different users get different responses\n\n"
                "import json\n\n\n"
                "# --- User database ---\n"
                "USERS = {\n"
                "    'token_admin_abc': {\n"
                "        'id': 1, 'username': 'admin',\n"
                "        'is_staff': True, 'role': 'admin',\n"
                "    },\n"
                "    'token_editor_def': {\n"
                "        'id': 2, 'username': 'editor',\n"
                "        'is_staff': False, 'role': 'editor',\n"
                "    },\n"
                "    'token_reader_ghi': {\n"
                "        'id': 3, 'username': 'reader',\n"
                "        'is_staff': False, 'role': 'reader',\n"
                "    },\n"
                "}\n\n"
                "ARTICLES = [\n"
                "    {'id': 1, 'title': 'Public Post', 'author_id': 2,\n"
                "     'status': 'published'},\n"
                "    {'id': 2, 'title': 'Draft Post', 'author_id': 2,\n"
                "     'status': 'draft'},\n"
                "    {'id': 3, 'title': 'Admin Note', 'author_id': 1,\n"
                "     'status': 'published'},\n"
                "]\n\n\n"
                "# --- Permission classes ---\n"
                "class IsAuthenticated:\n"
                "    def check(self, user, method, obj=None):\n"
                "        return user is not None\n\n"
                "class IsAdminUser:\n"
                "    def check(self, user, method, obj=None):\n"
                "        return user is not None and user.get('is_staff')\n\n"
                "class IsAuthenticatedOrReadOnly:\n"
                "    def check(self, user, method, obj=None):\n"
                "        if method in ('GET', 'HEAD', 'OPTIONS'):\n"
                "            return True\n"
                "        return user is not None\n\n"
                "class IsAuthorOrReadOnly:\n"
                "    def check(self, user, method, obj=None):\n"
                "        if method in ('GET', 'HEAD', 'OPTIONS'):\n"
                "            return True\n"
                "        if obj and user:\n"
                "            return obj.get('author_id') == user.get('id')\n"
                "        return False\n\n\n"
                "# --- API request simulator ---\n"
                "def authenticate(token):\n"
                "    if token and token in USERS:\n"
                "        return USERS[token]\n"
                "    return None\n\n\n"
                "def check_permissions(user, method, permissions, obj=None):\n"
                "    for perm in permissions:\n"
                "        if not perm.check(user, method, obj):\n"
                "            return False, type(perm).__name__\n"
                "    return True, None\n\n\n"
                "def api_call(method, path, token=None, permissions=None, obj=None):\n"
                "    permissions = permissions or []\n"
                "    user = authenticate(token)\n"
                "    user_label = user['username'] if user else 'anonymous'\n\n"
                "    allowed, denied_by = check_permissions(\n"
                "        user, method, permissions, obj\n"
                "    )\n\n"
                "    print(f'  {method} {path}')\n"
                "    print(f'  User: {user_label}')\n"
                "    if token:\n"
                "        print(f'  Token: {token[:20]}...')\n\n"
                "    if not allowed:\n"
                "        if user is None:\n"
                "            print(f'  -> 401 Unauthorized (not authenticated)')\n"
                "        else:\n"
                "            print(f'  -> 403 Forbidden (failed {denied_by})')\n"
                "    else:\n"
                "        print(f'  -> 200 OK (access granted)')\n"
                "    print()\n\n\n"
                "# --- Demo scenarios ---\n"
                "print('=' * 55)\n"
                "print('  Authentication & Permissions Demo')\n"
                "print('=' * 55)\n\n"
                "# Scenario 1: IsAuthenticatedOrReadOnly\n"
                "print('--- Scenario 1: IsAuthenticatedOrReadOnly ---')\n"
                "perms = [IsAuthenticatedOrReadOnly()]\n"
                "print('Anonymous GET (should succeed):')\n"
                "api_call('GET', '/api/articles/', permissions=perms)\n"
                "print('Anonymous POST (should fail):')\n"
                "api_call('POST', '/api/articles/', permissions=perms)\n"
                "print('Authenticated POST (should succeed):')\n"
                "api_call('POST', '/api/articles/', token='token_reader_ghi',\n"
                "         permissions=perms)\n\n"
                "# Scenario 2: IsAdminUser\n"
                "print('--- Scenario 2: IsAdminUser ---')\n"
                "perms = [IsAdminUser()]\n"
                "print('Regular user (should fail):')\n"
                "api_call('DELETE', '/api/articles/1/', token='token_editor_def',\n"
                "         permissions=perms)\n"
                "print('Admin user (should succeed):')\n"
                "api_call('DELETE', '/api/articles/1/', token='token_admin_abc',\n"
                "         permissions=perms)\n\n"
                "# Scenario 3: Object-level (IsAuthorOrReadOnly)\n"
                "print('--- Scenario 3: Object-Level Permissions ---')\n"
                "article = ARTICLES[0]  # author_id=2 (editor)\n"
                "perms = [IsAuthenticated(), IsAuthorOrReadOnly()]\n"
                "print(f'Article: \"{article[\"title\"]}\" by user_id={article[\"author_id\"]}')\n"
                "print()\n"
                "print('Author editing own article (should succeed):')\n"
                "api_call('PUT', '/api/articles/1/', token='token_editor_def',\n"
                "         permissions=perms, obj=article)\n"
                "print('Other user editing (should fail):')\n"
                "api_call('PUT', '/api/articles/1/', token='token_reader_ghi',\n"
                "         permissions=perms, obj=article)\n"
                "print('Other user reading (should succeed):')\n"
                "api_call('GET', '/api/articles/1/', token='token_reader_ghi',\n"
                "         permissions=perms, obj=article)\n\n"
                "# Summary\n"
                "print('--- Summary ---')\n"
                "print('Permission classes are checked in order.')\n"
                "print('If ANY permission denies access, the request is rejected.')\n"
                "print('Object-level permissions run after view-level permissions.')\n"
                "print('Use get_permissions() to vary permissions per action.')"
            ),
        )

    # ------------------------------------------------------------------
    # 8. Throttling and Pagination (code_example)
    # ------------------------------------------------------------------

    def _api_throttling_and_pagination(self, module):
        return ModuleContent(
            module=module,
            title="Throttling and Pagination",
            content_type="code_example",
            order=8,
            content=(
                "Throttling controls how often a client can make requests. "
                "Pagination controls how many results are returned per page. "
                "Both are essential for production APIs.\n\n"
                "Throttle classes:\n\n"
                "AnonRateThrottle \u2014 Limits unauthenticated users by IP address.\n\n"
                "UserRateThrottle \u2014 Limits authenticated users by user ID.\n\n"
                "ScopedRateThrottle \u2014 Lets you set different rates for different "
                "endpoints using the throttle_scope attribute.\n\n"
                "Pagination styles:\n\n"
                "PageNumberPagination \u2014 Classic page-based pagination with "
                "?page=2 query parameter.\n\n"
                "LimitOffsetPagination \u2014 Uses ?limit=10&offset=20 for flexible "
                "slicing. Common in APIs consumed by mobile apps.\n\n"
                "CursorPagination \u2014 Uses an opaque cursor for efficient "
                "pagination of large datasets. Prevents issues with items "
                "being added or removed between pages."
            ),
            code_snippet=(
                "# --- settings.py ---\n"
                "REST_FRAMEWORK = {\n"
                "    # Global throttle rates\n"
                "    'DEFAULT_THROTTLE_CLASSES': [\n"
                "        'rest_framework.throttling.AnonRateThrottle',\n"
                "        'rest_framework.throttling.UserRateThrottle',\n"
                "    ],\n"
                "    'DEFAULT_THROTTLE_RATES': {\n"
                "        'anon': '100/day',\n"
                "        'user': '1000/day',\n"
                "    },\n\n"
                "    # Global pagination\n"
                "    'DEFAULT_PAGINATION_CLASS':\n"
                "        'rest_framework.pagination.PageNumberPagination',\n"
                "    'PAGE_SIZE': 20,\n"
                "}\n\n\n"
                "# --- Custom throttle ---\n"
                "from rest_framework.throttling import UserRateThrottle\n\n\n"
                "class BurstRateThrottle(UserRateThrottle):\n"
                "    scope = 'burst'\n"
                "    # In settings: 'DEFAULT_THROTTLE_RATES': {'burst': '60/min'}\n\n\n"
                "class SustainedRateThrottle(UserRateThrottle):\n"
                "    scope = 'sustained'\n"
                "    # In settings: 'DEFAULT_THROTTLE_RATES': {'sustained': '1000/day'}\n\n\n"
                "# Apply to a ViewSet\n"
                "class ArticleViewSet(viewsets.ModelViewSet):\n"
                "    queryset = Article.objects.all()\n"
                "    serializer_class = ArticleSerializer\n"
                "    throttle_classes = [BurstRateThrottle, SustainedRateThrottle]\n\n\n"
                "# --- PageNumberPagination ---\n"
                "from rest_framework.pagination import (\n"
                "    PageNumberPagination,\n"
                "    LimitOffsetPagination,\n"
                "    CursorPagination,\n"
                ")\n\n\n"
                "class StandardPagination(PageNumberPagination):\n"
                "    page_size = 20\n"
                "    page_size_query_param = 'page_size'\n"
                "    max_page_size = 100\n\n"
                "# Response:\n"
                "# {\n"
                "#   \"count\": 150,\n"
                "#   \"next\": \"http://api.example.com/articles/?page=3\",\n"
                "#   \"previous\": \"http://api.example.com/articles/?page=1\",\n"
                "#   \"results\": [ ... ]\n"
                "# }\n\n\n"
                "# --- LimitOffsetPagination ---\n"
                "class FlexiblePagination(LimitOffsetPagination):\n"
                "    default_limit = 10\n"
                "    max_limit = 50\n\n"
                "# Usage: GET /api/articles/?limit=10&offset=20\n"
                "# Response:\n"
                "# {\n"
                "#   \"count\": 150,\n"
                "#   \"next\": \"http://api.example.com/articles/?limit=10&offset=30\",\n"
                "#   \"previous\": \"http://api.example.com/articles/?limit=10&offset=10\",\n"
                "#   \"results\": [ ... ]\n"
                "# }\n\n\n"
                "# --- CursorPagination ---\n"
                "class TimelinePagination(CursorPagination):\n"
                "    page_size = 20\n"
                "    ordering = '-created_at'\n"
                "    cursor_query_param = 'cursor'\n\n"
                "# Usage: GET /api/articles/?cursor=cD0yMDI0LTAx...\n"
                "# Response:\n"
                "# {\n"
                "#   \"next\": \"http://api.example.com/articles/?cursor=cD0yMDI0...\",\n"
                "#   \"previous\": null,\n"
                "#   \"results\": [ ... ]\n"
                "# }\n\n\n"
                "# --- Per-ViewSet pagination ---\n"
                "class ArticleViewSet(viewsets.ModelViewSet):\n"
                "    queryset = Article.objects.all()\n"
                "    serializer_class = ArticleSerializer\n"
                "    pagination_class = StandardPagination"
            ),
        )

    # ==================================================================
    # Middleware and Request Processing module (6.5)
    # ==================================================================

    def _seed_middleware_module(self):
        self.stdout.write("Seeding Middleware and Request Processing module...")

        category, created = Category.objects.get_or_create(
            slug="middleware",
            defaults={
                "name": "Middleware",
                "icon": "adjustments-horizontal",
                "description": "Learn how Django middleware processes requests and responses.",
                "order": 8,
            },
        )
        self.stdout.write(
            f"  Category 'Middleware': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="middleware",
            defaults={
                "title": "Middleware and Request Processing",
                "description": (
                    "Learn how Django middleware works, the request/response "
                    "cycle, built-in middleware components, and how to write "
                    "custom middleware for logging, timing, CORS, and more."
                ),
                "category": category,
                "difficulty": "intermediate",
                "order": 5,
                "estimated_time": 45,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Middleware and Request Processing': "
            f"{'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="views-and-urls").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Views and URL Patterns")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_middleware_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_middleware_sections(self, module):
        return [
            self._middleware_what_is_middleware(module),
            self._middleware_builtin_middleware(module),
            self._middleware_chain_visualization(module),
            self._middleware_custom_examples(module),
            self._middleware_common_patterns(module),
            self._middleware_request_response_modification(module),
            self._middleware_flow_demo(module),
            self._middleware_best_practices(module),
        ]

    # ------------------------------------------------------------------
    # 1. What is Middleware? (explanation) — 6.5.1
    # ------------------------------------------------------------------

    def _middleware_what_is_middleware(self, module):
        return ModuleContent(
            module=module,
            title="What is Middleware?",
            content_type="explanation",
            order=1,
            content=(
                "Middleware is a framework of hooks into Django's request/response "
                "processing. It is a lightweight, low-level plugin system for "
                "globally altering Django's input or output.\n\n"
                "Think of middleware as a series of layers that wrap around your "
                "view. When a request comes in, it passes through each middleware "
                "layer from top to bottom. When the view returns a response, it "
                "passes back through each layer from bottom to top.\n\n"
                "The Request/Response Cycle:\n"
                "1. Browser sends an HTTP request.\n"
                "2. Django's WSGI/ASGI handler receives it.\n"
                "3. The request passes through each middleware (top to bottom).\n"
                "4. URL resolver matches the request to a view.\n"
                "5. The view processes the request and returns a response.\n"
                "6. The response passes back through each middleware (bottom to top).\n"
                "7. Django sends the HTTP response to the browser.\n\n"
                "Middleware Hook Methods:\n\n"
                "__init__(self, get_response) — Called once when the server starts. "
                "The get_response callable is either the next middleware or the "
                "actual view for the last middleware in the chain.\n\n"
                "__call__(self, request) — Called on every request. This is where "
                "you add logic before the view (on the request) and after the view "
                "(on the response).\n\n"
                "process_view(self, request, view_func, view_args, view_kwargs) — "
                "Called just before Django calls the view. Receives the view "
                "function and its arguments.\n\n"
                "process_exception(self, request, exception) — Called when a view "
                "raises an exception. Can return an HttpResponse to handle the "
                "error.\n\n"
                "process_template_response(self, request, response) — Called after "
                "the view returns a TemplateResponse. Lets you modify the template "
                "or context before rendering.\n\n"
                "Key Concept: Middleware runs in order for requests (top to bottom "
                "in the MIDDLEWARE setting) and in reverse order for responses "
                "(bottom to top). This means the first middleware listed is the "
                "outermost layer — it sees the request first and the response last."
            ),
            code_snippet="",
        )

    # ------------------------------------------------------------------
    # 2. Built-in Middleware (code_example) — 6.5.1
    # ------------------------------------------------------------------

    def _middleware_builtin_middleware(self, module):
        return ModuleContent(
            module=module,
            title="Built-in Middleware Components",
            content_type="code_example",
            order=2,
            content=(
                "Django ships with several built-in middleware classes that handle "
                "security, sessions, authentication, and more. Here is the default "
                "MIDDLEWARE setting and what each component does:\n\n"
                "SecurityMiddleware — Handles SSL redirects, sets the "
                "Strict-Transport-Security header, and other security enhancements.\n\n"
                "SessionMiddleware — Enables session support. Attaches the session "
                "object to the request so views can read and write session data.\n\n"
                "CommonMiddleware — Handles URL rewriting (appending slashes), "
                "setting Content-Length headers, and forbidding access to "
                "DISALLOWED_USER_AGENTS.\n\n"
                "CsrfViewMiddleware — Adds Cross-Site Request Forgery protection "
                "by checking POST requests for a valid CSRF token.\n\n"
                "AuthenticationMiddleware — Associates the current user with the "
                "request using sessions. After this middleware runs, "
                "request.user is available in every view.\n\n"
                "MessageMiddleware — Enables the messages framework for one-time "
                "notifications (success, error, info, warning).\n\n"
                "XFrameOptionsMiddleware — Sets the X-Frame-Options header to "
                "prevent your site from being embedded in iframes (clickjacking "
                "protection)."
            ),
            code_snippet=(
                "# Django's default MIDDLEWARE setting\n"
                "# Each middleware is a dotted Python path to a class\n\n"
                "MIDDLEWARE = [\n"
                "    # --- Security layer (outermost) ---\n"
                "    'django.middleware.security.SecurityMiddleware',\n"
                "    # Handles HTTPS redirects, HSTS header, content type sniffing\n\n"
                "    # --- Session layer ---\n"
                "    'django.contrib.sessions.middleware.SessionMiddleware',\n"
                "    # Enables request.session for storing per-user data\n\n"
                "    # --- Common utilities ---\n"
                "    'django.middleware.common.CommonMiddleware',\n"
                "    # URL normalization (trailing slashes), Content-Length\n\n"
                "    # --- CSRF protection ---\n"
                "    'django.middleware.csrf.CsrfViewMiddleware',\n"
                "    # Validates CSRF tokens on POST/PUT/PATCH/DELETE\n\n"
                "    # --- Authentication ---\n"
                "    'django.contrib.auth.middleware.AuthenticationMiddleware',\n"
                "    # Sets request.user from the session\n\n"
                "    # --- Messages ---\n"
                "    'django.contrib.messages.middleware.MessageMiddleware',\n"
                "    # Enables django.contrib.messages for flash messages\n\n"
                "    # --- Clickjacking protection (innermost) ---\n"
                "    'django.middleware.clickjacking.XFrameOptionsMiddleware',\n"
                "    # Sets X-Frame-Options: DENY by default\n"
                "]\n\n"
                "# Order matters! For example:\n"
                "# - SessionMiddleware must come before AuthenticationMiddleware\n"
                "#   because auth reads from the session.\n"
                "# - CsrfViewMiddleware must come before any view that\n"
                "#   processes POST data."
            ),
        )

    # ------------------------------------------------------------------
    # 3. Middleware Chain Visualization (demo) — 6.5.2
    # ------------------------------------------------------------------

    def _middleware_chain_visualization(self, module):
        return ModuleContent(
            module=module,
            title="Middleware Chain Visualization",
            content_type="demo",
            order=3,
            content=(
                "This interactive demo simulates the middleware chain. Watch how "
                "a request flows down through each middleware layer, reaches the "
                "view, and then the response flows back up through the layers in "
                "reverse order. Each layer shows its timing."
            ),
            code_snippet=(
                "import time\n"
                "import random\n\n"
                "# Simulate Django's middleware chain\n"
                "# Each middleware is a layer that wraps around the view\n\n"
                "MIDDLEWARE_STACK = [\n"
                "    'SecurityMiddleware',\n"
                "    'SessionMiddleware',\n"
                "    'CommonMiddleware',\n"
                "    'CsrfViewMiddleware',\n"
                "    'AuthenticationMiddleware',\n"
                "    'MessageMiddleware',\n"
                "    'XFrameOptionsMiddleware',\n"
                "]\n\n\n"
                "def simulate_middleware_chain(url='/dashboard/'):\n"
                "    \"\"\"Simulate a request flowing through the middleware chain.\"\"\"\n"
                "    print('=' * 60)\n"
                "    print(f'  REQUEST: GET {url}')\n"
                "    print('=' * 60)\n"
                "    print()\n\n"
                "    # --- Request phase (top to bottom) ---\n"
                "    print('>>> REQUEST PHASE (top to bottom)')\n"
                "    print('-' * 60)\n"
                "    timings = []\n"
                "    indent = ''\n"
                "    for mw in MIDDLEWARE_STACK:\n"
                "        ms = round(random.uniform(0.1, 2.0), 2)\n"
                "        timings.append((mw, ms))\n"
                "        indent += '  '\n"
                "        print(f'{indent}-> {mw} ({ms} ms)')\n"
                "    print()\n\n"
                "    # --- View execution ---\n"
                "    view_ms = round(random.uniform(5.0, 25.0), 2)\n"
                "    print(f'{indent}  ** VIEW: dashboard_view() ({view_ms} ms) **')\n"
                "    print()\n\n"
                "    # --- Response phase (bottom to top) ---\n"
                "    print('<<< RESPONSE PHASE (bottom to top)')\n"
                "    print('-' * 60)\n"
                "    for mw, req_ms in reversed(timings):\n"
                "        resp_ms = round(random.uniform(0.05, 1.0), 2)\n"
                "        print(f'{indent}<- {mw} ({resp_ms} ms)')\n"
                "        indent = indent[:-2]\n"
                "    print()\n\n"
                "    # --- Summary ---\n"
                "    total = sum(t for _, t in timings) + view_ms\n"
                "    print('=' * 60)\n"
                "    print(f'  RESPONSE: 200 OK  (total ~ {total:.1f} ms)')\n"
                "    print('=' * 60)\n"
                "    print()\n\n"
                "    # --- ASCII diagram ---\n"
                "    print('MIDDLEWARE CHAIN DIAGRAM:')\n"
                "    print()\n"
                "    width = 40\n"
                "    for i, mw in enumerate(MIDDLEWARE_STACK):\n"
                "        pad = ' ' * (i * 2)\n"
                "        box_w = width - (i * 4)\n"
                "        if box_w < len(mw) + 4:\n"
                "            box_w = len(mw) + 4\n"
                "        label = mw.center(box_w - 2)\n"
                "        print(f\"{pad}+{'-' * box_w}+\")\n"
                "        print(f\"{pad}|{label}|\")\n"
                "        print(f\"{pad}| {'REQUEST -->'.center(box_w - 2)} |\")\n"
                "    core = ' ' * (len(MIDDLEWARE_STACK) * 2)\n"
                "    print(f\"{core}+{'-' * 14}+\")\n"
                "    print(f\"{core}|  YOUR VIEW  |\")\n"
                "    print(f\"{core}+{'-' * 14}+\")\n"
                "    for i, mw in enumerate(reversed(MIDDLEWARE_STACK)):\n"
                "        idx = len(MIDDLEWARE_STACK) - 1 - i\n"
                "        pad = ' ' * (idx * 2)\n"
                "        box_w = width - (idx * 4)\n"
                "        if box_w < len(mw) + 4:\n"
                "            box_w = len(mw) + 4\n"
                "        print(f\"{pad}| {'<-- RESPONSE'.center(box_w - 2)} |\")\n"
                "        print(f\"{pad}+{'-' * box_w}+\")\n"
                "    print()\n\n\n"
                "# Run the simulation\n"
                "simulate_middleware_chain('/dashboard/')\n"
            ),
        )

    # ------------------------------------------------------------------
    # 4. Custom Middleware Examples (code_example) — 6.5.3
    # ------------------------------------------------------------------

    def _middleware_custom_examples(self, module):
        return ModuleContent(
            module=module,
            title="Writing Custom Middleware",
            content_type="code_example",
            order=4,
            content=(
                "Django supports two styles for writing custom middleware:\n\n"
                "1. Function-based middleware — A factory function that receives "
                "get_response and returns a middleware callable. This is the "
                "modern, recommended approach.\n\n"
                "2. Class-based middleware (MiddlewareMixin) — A class that "
                "inherits from MiddlewareMixin and defines hook methods like "
                "process_request and process_response. This is the older style "
                "but still widely used.\n\n"
                "Both styles let you run code before the view (on the request) "
                "and after the view (on the response). The examples below show "
                "a logging middleware and a timing middleware in both styles."
            ),
            code_snippet=(
                "# ============================================\n"
                "# Style 1: Function-based middleware (modern)\n"
                "# ============================================\n\n"
                "# --- Logging Middleware ---\n"
                "def logging_middleware(get_response):\n"
                "    \"\"\"\n"
                "    Logs every request method and path.\n"
                "    get_response is the next middleware or the view.\n"
                "    \"\"\"\n"
                "    def middleware(request):\n"
                "        # Code before the view\n"
                "        print(f'[LOG] {request.method} {request.path}')\n\n"
                "        response = get_response(request)  # Call the view\n\n"
                "        # Code after the view\n"
                "        print(f'[LOG] Response status: {response.status_code}')\n"
                "        return response\n\n"
                "    return middleware\n\n\n"
                "# --- Timing Middleware ---\n"
                "import time\n\n"
                "def timing_middleware(get_response):\n"
                "    \"\"\"Measures how long each request takes to process.\"\"\"\n"
                "    def middleware(request):\n"
                "        start = time.time()\n\n"
                "        response = get_response(request)\n\n"
                "        duration = time.time() - start\n"
                "        print(f'[TIMING] {request.path} took {duration:.3f}s')\n"
                "        response['X-Request-Duration'] = f'{duration:.3f}s'\n"
                "        return response\n\n"
                "    return middleware\n\n\n"
                "# ============================================\n"
                "# Style 2: Class-based middleware (legacy)\n"
                "# ============================================\n\n"
                "# from django.utils.deprecation import MiddlewareMixin\n\n"
                "class TimingMiddleware:  # would inherit MiddlewareMixin\n"
                "    \"\"\"Class-based version of the timing middleware.\"\"\"\n\n"
                "    def __init__(self, get_response):\n"
                "        self.get_response = get_response\n\n"
                "    def __call__(self, request):\n"
                "        # process_request logic\n"
                "        request._start_time = time.time()\n\n"
                "        response = self.get_response(request)\n\n"
                "        # process_response logic\n"
                "        duration = time.time() - request._start_time\n"
                "        response['X-Request-Duration'] = f'{duration:.3f}s'\n"
                "        return response\n\n\n"
                "# To install custom middleware, add the dotted path to MIDDLEWARE:\n"
                "# MIDDLEWARE = [\n"
                "#     ...\n"
                "#     'myapp.middleware.logging_middleware',\n"
                "#     'myapp.middleware.TimingMiddleware',\n"
                "# ]"
            ),
        )

    # ------------------------------------------------------------------
    # 5. Common Middleware Patterns (code_example) — 6.5.3
    # ------------------------------------------------------------------

    def _middleware_common_patterns(self, module):
        return ModuleContent(
            module=module,
            title="Common Middleware Patterns",
            content_type="code_example",
            order=5,
            content=(
                "Here are four real-world middleware patterns you will encounter "
                "in production Django applications:\n\n"
                "CORS Middleware — Adds Cross-Origin Resource Sharing headers so "
                "browsers allow requests from different domains to your API.\n\n"
                "Request ID Middleware — Generates a unique identifier for each "
                "request, making it easy to trace a single request through logs.\n\n"
                "Maintenance Mode Middleware — Returns a 503 Service Unavailable "
                "response when the site is under maintenance, without changing "
                "any view code.\n\n"
                "IP Whitelist Middleware — Restricts access to the application "
                "based on the client's IP address."
            ),
            code_snippet=(
                "import uuid\n"
                "import time\n\n\n"
                "# --- 1. CORS Middleware ---\n"
                "ALLOWED_ORIGINS = [\n"
                "    'https://frontend.example.com',\n"
                "    'https://app.example.com',\n"
                "]\n\n"
                "def cors_middleware(get_response):\n"
                "    \"\"\"Add CORS headers to allow cross-origin requests.\"\"\"\n"
                "    def middleware(request):\n"
                "        response = get_response(request)\n"
                "        origin = request.META.get('HTTP_ORIGIN', '')\n"
                "        if origin in ALLOWED_ORIGINS:\n"
                "            response['Access-Control-Allow-Origin'] = origin\n"
                "            response['Access-Control-Allow-Methods'] = (\n"
                "                'GET, POST, PUT, PATCH, DELETE, OPTIONS'\n"
                "            )\n"
                "            response['Access-Control-Allow-Headers'] = (\n"
                "                'Content-Type, Authorization'\n"
                "            )\n"
                "        return response\n"
                "    return middleware\n\n\n"
                "# --- 2. Request ID Middleware ---\n"
                "def request_id_middleware(get_response):\n"
                "    \"\"\"Attach a unique ID to every request for tracing.\"\"\"\n"
                "    def middleware(request):\n"
                "        request_id = str(uuid.uuid4())[:8]\n"
                "        request.id = request_id\n"
                "        print(f'[{request_id}] {request.method} {request.path}')\n\n"
                "        response = get_response(request)\n\n"
                "        response['X-Request-ID'] = request_id\n"
                "        print(f'[{request_id}] -> {response.status_code}')\n"
                "        return response\n"
                "    return middleware\n\n\n"
                "# --- 3. Maintenance Mode Middleware ---\n"
                "MAINTENANCE_MODE = False  # Toggle in settings or env var\n"
                "MAINTENANCE_BYPASS_IPS = ['127.0.0.1']\n\n"
                "def maintenance_middleware(get_response):\n"
                "    \"\"\"Return 503 when site is in maintenance mode.\"\"\"\n"
                "    def middleware(request):\n"
                "        client_ip = request.META.get('REMOTE_ADDR', '')\n"
                "        if MAINTENANCE_MODE and client_ip not in MAINTENANCE_BYPASS_IPS:\n"
                "            # In real Django: return HttpResponse('...', status=503)\n"
                "            print(f'[MAINTENANCE] Blocked {client_ip} -> 503')\n"
                "            return {'status': 503, 'body': 'Site under maintenance'}\n"
                "        return get_response(request)\n"
                "    return middleware\n\n\n"
                "# --- 4. IP Whitelist Middleware ---\n"
                "ALLOWED_IPS = ['127.0.0.1', '10.0.0.0/8']\n\n"
                "def ip_whitelist_middleware(get_response):\n"
                "    \"\"\"Only allow requests from whitelisted IP addresses.\"\"\"\n"
                "    def middleware(request):\n"
                "        client_ip = request.META.get('REMOTE_ADDR', '')\n"
                "        if client_ip not in ALLOWED_IPS:\n"
                "            print(f'[BLOCKED] IP {client_ip} not in whitelist -> 403')\n"
                "            return {'status': 403, 'body': 'Forbidden'}\n"
                "        return get_response(request)\n"
                "    return middleware"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Request/Response Modification (code_example) — 6.5.3
    # ------------------------------------------------------------------

    def _middleware_request_response_modification(self, module):
        return ModuleContent(
            module=module,
            title="Request and Response Modification",
            content_type="code_example",
            order=6,
            content=(
                "Middleware can modify both the request (before the view) and "
                "the response (after the view). This is powerful for adding "
                "attributes, headers, or transforming content.\n\n"
                "Request modification — Add custom attributes to the request "
                "object that your views can use. For example, attaching the "
                "user's timezone or a request timestamp.\n\n"
                "Response modification — Add headers, transform the response "
                "body, or wrap the response in additional processing.\n\n"
                "The process_view hook — Called just before the view function "
                "runs. You can inspect or modify the view arguments.\n\n"
                "The process_exception hook — Called when a view raises an "
                "exception. You can log the error, send alerts, or return a "
                "custom error response."
            ),
            code_snippet=(
                "import time\n"
                "import traceback\n\n\n"
                "# --- Middleware that modifies the REQUEST ---\n"
                "def request_enrichment_middleware(get_response):\n"
                "    \"\"\"Add useful attributes to every request.\"\"\"\n"
                "    def middleware(request):\n"
                "        # Add a timestamp so views know when the request arrived\n"
                "        request.timestamp = time.time()\n\n"
                "        # Add a flag for AJAX/fetch requests\n"
                "        request.is_ajax = (\n"
                "            request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest'\n"
                "        )\n\n"
                "        # Add client IP (handles proxies)\n"
                "        forwarded = request.META.get('HTTP_X_FORWARDED_FOR')\n"
                "        if forwarded:\n"
                "            request.client_ip = forwarded.split(',')[0].strip()\n"
                "        else:\n"
                "            request.client_ip = request.META.get('REMOTE_ADDR', '')\n\n"
                "        return get_response(request)\n"
                "    return middleware\n\n\n"
                "# --- Middleware that modifies the RESPONSE ---\n"
                "def response_headers_middleware(get_response):\n"
                "    \"\"\"Add custom headers to every response.\"\"\"\n"
                "    def middleware(request):\n"
                "        response = get_response(request)\n\n"
                "        # Security headers\n"
                "        response['X-Content-Type-Options'] = 'nosniff'\n"
                "        response['X-XSS-Protection'] = '1; mode=block'\n"
                "        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'\n\n"
                "        # Custom server header\n"
                "        response['X-Powered-By'] = 'Django Learning Dashboard'\n\n"
                "        return response\n"
                "    return middleware\n\n\n"
                "# --- process_view hook ---\n"
                "class ViewInspectorMiddleware:\n"
                "    \"\"\"Demonstrates the process_view hook.\"\"\"\n\n"
                "    def __init__(self, get_response):\n"
                "        self.get_response = get_response\n\n"
                "    def __call__(self, request):\n"
                "        return self.get_response(request)\n\n"
                "    def process_view(self, request, view_func, view_args, view_kwargs):\n"
                "        \"\"\"Called just before the view. Return None to continue.\"\"\"\n"
                "        print(f'[VIEW] About to call: {view_func.__name__}')\n"
                "        print(f'[VIEW] Args: {view_args}, Kwargs: {view_kwargs}')\n"
                "        return None  # Returning None means 'continue normally'\n\n\n"
                "# --- process_exception hook ---\n"
                "class ExceptionHandlerMiddleware:\n"
                "    \"\"\"Demonstrates the process_exception hook.\"\"\"\n\n"
                "    def __init__(self, get_response):\n"
                "        self.get_response = get_response\n\n"
                "    def __call__(self, request):\n"
                "        return self.get_response(request)\n\n"
                "    def process_exception(self, request, exception):\n"
                "        \"\"\"Called when a view raises an exception.\"\"\"\n"
                "        print(f'[ERROR] {type(exception).__name__}: {exception}')\n"
                "        print(f'[ERROR] Path: {request.path}')\n"
                "        # In production: log to Sentry, send alert, etc.\n"
                "        # Return None to let Django's default handling continue\n"
                "        # Return an HttpResponse to handle it yourself\n"
                "        return None"
            ),
        )

    # ------------------------------------------------------------------
    # 7. Request/Response Flow Demo (demo) — 6.5.4
    # ------------------------------------------------------------------

    def _middleware_flow_demo(self, module):
        return ModuleContent(
            module=module,
            title="Request/Response Flow Demo",
            content_type="demo",
            order=7,
            content=(
                "This interactive demo simulates the full request/response flow "
                "through Django's middleware stack. It shows three scenarios:\n\n"
                "1. Normal request — A successful request that passes through all "
                "middleware, reaches the view, and returns a 200 response.\n\n"
                "2. Exception in view — The view raises an error, triggering the "
                "process_exception hook in middleware.\n\n"
                "3. Redirect by middleware — A middleware short-circuits the chain "
                "and returns a redirect before the request reaches the view."
            ),
            code_snippet=(
                "import time\n"
                "import random\n\n"
                "# ============================================\n"
                "# Simulated middleware and view functions\n"
                "# (Pure Python — no Django imports needed)\n"
                "# ============================================\n\n"
                "class FakeRequest:\n"
                "    def __init__(self, method, path, user=None):\n"
                "        self.method = method\n"
                "        self.path = path\n"
                "        self.user = user or 'anonymous'\n"
                "        self.META = {'REMOTE_ADDR': '127.0.0.1'}\n"
                "        self.headers = {}\n\n"
                "class FakeResponse:\n"
                "    def __init__(self, status, body=''):\n"
                "        self.status_code = status\n"
                "        self.body = body\n"
                "        self.headers = {}\n"
                "    def __repr__(self):\n"
                "        return f'Response({self.status_code})'\n\n\n"
                "def run_scenario(name, request, view_func, middleware_list):\n"
                "    \"\"\"Simulate a request through the middleware chain.\"\"\"\n"
                "    print(f'\\n{\"=\" * 60}')\n"
                "    print(f'  SCENARIO: {name}')\n"
                "    print(f'  {request.method} {request.path} (user={request.user})')\n"
                "    print(f'{\"=\" * 60}\\n')\n\n"
                "    # Build the chain: wrap view with each middleware (inside-out)\n"
                "    handler = view_func\n"
                "    for mw_name, mw_func in reversed(middleware_list):\n"
                "        handler = mw_func(handler, mw_name)\n\n"
                "    # Execute\n"
                "    response = handler(request)\n"
                "    print(f'\\n  FINAL RESPONSE: {response.status_code}')\n"
                "    print(f'  Headers: {response.headers}')\n"
                "    print()\n\n\n"
                "def make_middleware(get_response, name):\n"
                "    \"\"\"Generic middleware wrapper that logs entry/exit.\"\"\"\n"
                "    def middleware(request):\n"
                "        print(f'  >> {name}: processing request')\n"
                "        response = get_response(request)\n"
                "        print(f'  << {name}: processing response ({response.status_code})')\n"
                "        response.headers[f'X-{name}'] = 'processed'\n"
                "        return response\n"
                "    return middleware\n\n\n"
                "def auth_middleware(get_response, name):\n"
                "    \"\"\"Middleware that redirects unauthenticated users.\"\"\"\n"
                "    def middleware(request):\n"
                "        print(f'  >> {name}: checking authentication')\n"
                "        if request.user == 'anonymous' and '/admin/' in request.path:\n"
                "            print(f'  !! {name}: REDIRECT -> /login/ (not authenticated)')\n"
                "            return FakeResponse(302, 'Redirect to /login/')\n"
                "        response = get_response(request)\n"
                "        print(f'  << {name}: response OK')\n"
                "        return response\n"
                "    return middleware\n\n\n"
                "# --- Views ---\n"
                "def normal_view(request):\n"
                "    print(f'  ** VIEW: Rendering dashboard for {request.user}')\n"
                "    return FakeResponse(200, 'Dashboard content')\n\n"
                "def error_view(request):\n"
                "    print(f'  ** VIEW: Processing...')\n"
                "    print(f'  ** VIEW: ERROR! Something went wrong!')\n"
                "    # Simulate exception handling (in real Django, process_exception fires)\n"
                "    print(f'  !! process_exception: caught ValueError')\n"
                "    return FakeResponse(500, 'Internal Server Error')\n\n\n"
                "# --- Define middleware stack ---\n"
                "standard_middleware = [\n"
                "    ('SecurityMiddleware', make_middleware),\n"
                "    ('SessionMiddleware', make_middleware),\n"
                "    ('AuthMiddleware', auth_middleware),\n"
                "    ('CsrfMiddleware', make_middleware),\n"
                "]\n\n"
                "# === Scenario 1: Normal request ===\n"
                "run_scenario(\n"
                "    'Normal Request',\n"
                "    FakeRequest('GET', '/dashboard/', user='alice'),\n"
                "    normal_view,\n"
                "    standard_middleware,\n"
                ")\n\n"
                "# === Scenario 2: Exception in view ===\n"
                "run_scenario(\n"
                "    'Exception in View',\n"
                "    FakeRequest('POST', '/submit/', user='bob'),\n"
                "    error_view,\n"
                "    standard_middleware,\n"
                ")\n\n"
                "# === Scenario 3: Redirect by middleware ===\n"
                "run_scenario(\n"
                "    'Redirect by Middleware (unauthenticated admin access)',\n"
                "    FakeRequest('GET', '/admin/dashboard/'),\n"
                "    normal_view,\n"
                "    standard_middleware,\n"
                ")"
            ),
        )

    # ------------------------------------------------------------------
    # 8. Best Practices (explanation) — 6.5.4
    # ------------------------------------------------------------------

    def _middleware_best_practices(self, module):
        return ModuleContent(
            module=module,
            title="Middleware Best Practices",
            content_type="explanation",
            order=8,
            content=(
                "Middleware Ordering Matters\n\n"
                "The order of middleware in the MIDDLEWARE setting is critical. "
                "Each middleware depends on the ones above it. For example:\n"
                "- SessionMiddleware must come before AuthenticationMiddleware "
                "because auth reads from the session.\n"
                "- SecurityMiddleware should be first so it can enforce HTTPS "
                "before any other processing.\n"
                "- Your custom middleware usually goes after Django's built-in "
                "middleware, unless it needs to run before a specific layer.\n\n"
                "Keep Middleware Lightweight\n\n"
                "Middleware runs on every single request. Heavy processing in "
                "middleware slows down your entire application. Follow these "
                "guidelines:\n"
                "- Avoid database queries in middleware when possible.\n"
                "- Cache expensive computations.\n"
                "- Use early returns to skip processing when the middleware "
                "does not apply to the current request.\n"
                "- Profile your middleware to measure its impact.\n\n"
                "When to Use Middleware vs Decorators vs Mixins\n\n"
                "Middleware — Use when the logic applies to ALL requests globally. "
                "Examples: security headers, logging, CORS.\n\n"
                "Decorators — Use when the logic applies to specific views. "
                "Examples: @login_required, @cache_page, @require_POST.\n\n"
                "Mixins — Use when the logic applies to class-based views and "
                "you want reusable behavior. Examples: LoginRequiredMixin, "
                "PermissionRequiredMixin.\n\n"
                "Rule of thumb: If you need it everywhere, use middleware. If "
                "you need it on specific views, use a decorator or mixin.\n\n"
                "Testing Middleware\n\n"
                "Test middleware in isolation by creating a mock get_response "
                "callable and a mock request:\n"
                "1. Create a simple function that returns a response as your "
                "get_response.\n"
                "2. Instantiate your middleware with that function.\n"
                "3. Create a request using RequestFactory.\n"
                "4. Call the middleware and assert on the response.\n\n"
                "This approach lets you test middleware without running the "
                "full Django request cycle."
            ),
            code_snippet="",
        )
