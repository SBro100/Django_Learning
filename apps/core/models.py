from django.db import models


class Category(models.Model):
    """Categories for organizing modules (e.g., Models, Views, API)."""
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['order']

    def __str__(self):
        return self.name


class DifficultyLevel(models.TextChoices):
    BEGINNER = 'beginner', 'Beginner'
    INTERMEDIATE = 'intermediate', 'Intermediate'
    ADVANCED = 'advanced', 'Advanced'


class Module(models.Model):
    """A learning module focused on a specific Django concept."""
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name='modules'
    )
    difficulty = models.CharField(
        max_length=20, choices=DifficultyLevel.choices
    )
    order = models.PositiveIntegerField(default=0)
    estimated_time = models.PositiveIntegerField(
        help_text='Estimated time in minutes'
    )
    prerequisites = models.ManyToManyField(
        'self', blank=True, symmetrical=False
    )
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['difficulty', 'order']
        indexes = [
            models.Index(fields=['difficulty', 'order']),
            models.Index(fields=['category', 'difficulty']),
            models.Index(fields=['is_published', 'difficulty']),
        ]

    def __str__(self):
        return self.title


class ModuleContent(models.Model):
    """Content sections within a module."""
    CONTENT_TYPE_CHOICES = [
        ('explanation', 'Explanation'),
        ('code_example', 'Code Example'),
        ('demo', 'Interactive Demo'),
        ('quiz', 'Quiz'),
    ]

    module = models.ForeignKey(
        Module, on_delete=models.CASCADE, related_name='contents'
    )
    title = models.CharField(max_length=200)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)
    content = models.TextField()
    code_snippet = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f'{self.module.title} - {self.title}'
