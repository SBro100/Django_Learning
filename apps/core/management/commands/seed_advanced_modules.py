"""
Management command to seed advanced modules with educational content,
interactive demos, and reference material.
"""

from django.core.management.base import BaseCommand

from apps.core.models import Category, Module, ModuleContent


class Command(BaseCommand):
    help = "Seed advanced modules with content."

    def handle(self, *args, **options):
        self._seed_signals_module()
        self._seed_caching_module()
        self._seed_testing_module()
        self._seed_security_module()
        self._seed_async_module()
        self.stdout.write(self.style.SUCCESS("\nAll advanced modules seeded!"))

    # ==================================================================
    # Signals and Receivers module (7.1)
    # ==================================================================

    def _seed_signals_module(self):
        self.stdout.write("Seeding Signals and Receivers module...")

        category, created = Category.objects.get_or_create(
            slug="signals",
            defaults={
                "name": "Signals",
                "icon": "bolt",
                "description": "Learn how Django signals enable decoupled, event-driven communication between components.",
                "order": 9,
            },
        )
        self.stdout.write(
            f"  Category 'Signals': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="signals-and-receivers",
            defaults={
                "title": "Signals and Receivers",
                "description": (
                    "Learn how Django's signal dispatcher lets different parts of "
                    "your application communicate without tight coupling. Explore "
                    "built-in signals, create custom signals, and follow best "
                    "practices for event-driven Django development."
                ),
                "category": category,
                "difficulty": "advanced",
                "order": 1,
                "estimated_time": 40,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Signals and Receivers': {'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="models-and-migrations").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Models and Migrations")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_signals_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_signals_sections(self, module):
        return [
            self._signals_what_are_signals(module),
            self._signals_builtin_signals(module),
            self._signals_live_demo(module),
            self._signals_flow_visualization(module),
            self._signals_custom_signals(module),
            self._signals_receiver_patterns(module),
            self._signals_practical_examples(module),
            self._signals_best_practices(module),
        ]

    # ------------------------------------------------------------------
    # 1. What are Django Signals? (explanation)
    # ------------------------------------------------------------------

    def _signals_what_are_signals(self, module):
        return ModuleContent(
            module=module,
            title="What are Django Signals?",
            content_type="explanation",
            order=1,
            content=(
                "Django includes a signal dispatcher that allows decoupled "
                "applications to get notified when actions occur elsewhere in "
                "the framework. In essence, signals let certain senders notify "
                "a set of receivers that some action has taken place.\n\n"
                "This follows the Observer Pattern from software design: one "
                "component (the sender) broadcasts an event, and any number of "
                "other components (receivers) can listen for and react to that "
                "event, without the sender needing to know who is listening.\n\n"
                "The three core concepts are:\n\n"
                "Signal \u2014 The event itself. Django provides built-in signals "
                "like pre_save and post_save, and you can define your own. A "
                "signal is an instance of django.dispatch.Signal.\n\n"
                "Sender \u2014 The class or object that triggers the signal. For "
                "example, when you call model.save(), Django sends the pre_save "
                "signal with the model class as the sender.\n\n"
                "Receiver \u2014 A function that gets called when the signal is "
                "sent. Receivers are connected to signals and are invoked with "
                "keyword arguments that describe the event.\n\n"
                "Signals fire at specific points in the request lifecycle:\n"
                "1. request_started fires when Django begins processing an HTTP request.\n"
                "2. pre_save fires just before a model's save() method writes to the database.\n"
                "3. post_save fires immediately after the database write completes.\n"
                "4. pre_delete and post_delete fire around deletion.\n"
                "5. request_finished fires after Django finishes processing the request.\n\n"
                "Signals are synchronous by default \u2014 every connected receiver "
                "runs in the same thread and process as the sender. This means "
                "a slow receiver will slow down the operation that triggered the signal."
            ),
        )

    # ------------------------------------------------------------------
    # 2. Built-in Signals (code_example)
    # ------------------------------------------------------------------

    def _signals_builtin_signals(self, module):
        return ModuleContent(
            module=module,
            title="Built-in Signals",
            content_type="code_example",
            order=2,
            content=(
                "Django ships with several built-in signals that cover the most "
                "common events in a web application. The model signals are the "
                "most frequently used:\n\n"
                "\u2022 pre_save / post_save \u2014 Fired before and after a model's "
                "save() method.\n"
                "\u2022 pre_delete / post_delete \u2014 Fired before and after a model's "
                "delete() method.\n"
                "\u2022 m2m_changed \u2014 Fired when a ManyToManyField is modified.\n"
                "\u2022 request_started / request_finished \u2014 Fired at the beginning "
                "and end of each HTTP request.\n\n"
                "There are two ways to connect a receiver to a signal:\n"
                "1. The @receiver decorator \u2014 clean and explicit.\n"
                "2. Signal.connect() \u2014 useful when you need to connect "
                "programmatically or conditionally."
            ),
            code_snippet=(
                "from django.db.models.signals import (\n"
                "    pre_save, post_save,\n"
                "    pre_delete, post_delete,\n"
                "    m2m_changed,\n"
                ")\n"
                "from django.core.signals import request_started, request_finished\n"
                "from django.dispatch import receiver\n\n\n"
                "# --- Method 1: Using the @receiver decorator ---\n\n"
                "@receiver(post_save, sender=Article)\n"
                "def notify_on_article_save(sender, instance, created, **kwargs):\n"
                "    if created:\n"
                "        print(f'New article created: {instance.title}')\n"
                "    else:\n"
                "        print(f'Article updated: {instance.title}')\n\n\n"
                "@receiver(pre_delete, sender=Article)\n"
                "def log_article_deletion(sender, instance, **kwargs):\n"
                "    print(f'About to delete article: {instance.title}')\n\n\n"
                "@receiver(post_delete, sender=Article)\n"
                "def cleanup_after_delete(sender, instance, **kwargs):\n"
                "    print(f'Article deleted: {instance.title}')\n\n\n"
                "# --- Method 2: Using Signal.connect() ---\n\n"
                "def on_request_started(sender, **kwargs):\n"
                "    print('Request started')\n\n\n"
                "def on_request_finished(sender, **kwargs):\n"
                "    print('Request finished')\n\n\n"
                "request_started.connect(on_request_started)\n"
                "request_finished.connect(on_request_finished)\n\n\n"
                "# --- Listening to ManyToMany changes ---\n\n"
                "@receiver(m2m_changed, sender=Article.tags.through)\n"
                "def on_tags_changed(sender, instance, action, **kwargs):\n"
                "    if action == 'post_add':\n"
                "        print(f'Tags added to {instance.title}')\n"
                "    elif action == 'post_remove':\n"
                "        print(f'Tags removed from {instance.title}')\n"
                "    elif action == 'post_clear':\n"
                "        print(f'All tags cleared from {instance.title}')"
            ),
        )

    # ------------------------------------------------------------------
    # 3. Live Signal Demo (demo)
    # ------------------------------------------------------------------

    def _signals_live_demo(self, module):
        return ModuleContent(
            module=module,
            title="Live Signal Demo",
            content_type="demo",
            order=3,
            content=(
                "See Django signals in action! This interactive demo simulates "
                "model save and delete operations, showing exactly which signals "
                "fire at each step and in what order. Watch the output to "
                "understand the signal lifecycle during common database operations."
            ),
            code_snippet=(
                "# Live Signal Demo\n"
                "# Simulates Django model signals in pure Python\n\n"
                "import time\n\n"
                "class Signal:\n"
                "    def __init__(self, name):\n"
                "        self.name = name\n"
                "        self.receivers = []\n\n"
                "    def connect(self, receiver, sender=None):\n"
                "        self.receivers.append((receiver, sender))\n\n"
                "    def send(self, sender, **kwargs):\n"
                "        results = []\n"
                "        for receiver, expected_sender in self.receivers:\n"
                "            if expected_sender is None or expected_sender == sender:\n"
                "                start = time.perf_counter()\n"
                "                result = receiver(sender=sender, signal=self, **kwargs)\n"
                "                elapsed = (time.perf_counter() - start) * 1000\n"
                "                results.append((receiver.__name__, result, elapsed))\n"
                "        return results\n\n\n"
                "# Create built-in signals\n"
                "pre_save = Signal('pre_save')\n"
                "post_save = Signal('post_save')\n"
                "pre_delete = Signal('pre_delete')\n"
                "post_delete = Signal('post_delete')\n\n\n"
                "class FakeDB:\n"
                "    \"\"\"Simulates a database.\"\"\"\n"
                "    store = {}\n"
                "    next_id = 1\n\n"
                "    @classmethod\n"
                "    def insert(cls, table, data):\n"
                "        pk = cls.next_id\n"
                "        cls.next_id += 1\n"
                "        cls.store.setdefault(table, {})[pk] = data\n"
                "        return pk\n\n"
                "    @classmethod\n"
                "    def update(cls, table, pk, data):\n"
                "        cls.store.setdefault(table, {})[pk] = data\n\n"
                "    @classmethod\n"
                "    def delete(cls, table, pk):\n"
                "        cls.store.get(table, {}).pop(pk, None)\n\n\n"
                "class Model:\n"
                "    \"\"\"Simulates a Django model with signal support.\"\"\"\n"
                "    _table = 'default'\n\n"
                "    def __init__(self, **kwargs):\n"
                "        self.pk = None\n"
                "        for k, v in kwargs.items():\n"
                "            setattr(self, k, v)\n\n"
                "    def save(self):\n"
                "        created = self.pk is None\n"
                "        print(f'  \\u2192 pre_save signal sent for {type(self).__name__}')\n"
                "        pre_save.send(sender=type(self), instance=self, created=created)\n\n"
                "        if created:\n"
                "            self.pk = FakeDB.insert(self._table, self.__dict__.copy())\n"
                "            print(f'  \\u2192 [DB] INSERT into {self._table} (pk={self.pk})')\n"
                "        else:\n"
                "            FakeDB.update(self._table, self.pk, self.__dict__.copy())\n"
                "            print(f'  \\u2192 [DB] UPDATE {self._table} (pk={self.pk})')\n\n"
                "        print(f'  \\u2192 post_save signal sent (created={created})')\n"
                "        post_save.send(sender=type(self), instance=self, created=created)\n\n"
                "    def delete(self):\n"
                "        print(f'  \\u2192 pre_delete signal sent for {type(self).__name__}')\n"
                "        pre_delete.send(sender=type(self), instance=self)\n\n"
                "        FakeDB.delete(self._table, self.pk)\n"
                "        print(f'  \\u2192 [DB] DELETE from {self._table} (pk={self.pk})')\n\n"
                "        print(f'  \\u2192 post_delete signal sent')\n"
                "        post_delete.send(sender=type(self), instance=self)\n"
                "        self.pk = None\n\n\n"
                "class Article(Model):\n"
                "    _table = 'articles'\n\n\n"
                "# Connect signal receivers\n"
                "def on_pre_save(sender, instance, created, **kw):\n"
                "    action = 'CREATE' if created else 'UPDATE'\n"
                "    print(f'    [pre_save] About to {action}: {instance.title}')\n\n"
                "def on_post_save(sender, instance, created, **kw):\n"
                "    action = 'created' if created else 'updated'\n"
                "    print(f'    [post_save] Successfully {action}: {instance.title}')\n\n"
                "def on_pre_delete(sender, instance, **kw):\n"
                "    print(f'    [pre_delete] About to delete: {instance.title}')\n\n"
                "def on_post_delete(sender, instance, **kw):\n"
                "    print(f'    [post_delete] Deleted: {instance.title}')\n\n\n"
                "pre_save.connect(on_pre_save, sender=Article)\n"
                "post_save.connect(on_post_save, sender=Article)\n"
                "pre_delete.connect(on_pre_delete, sender=Article)\n"
                "post_delete.connect(on_post_delete, sender=Article)\n\n\n"
                "# === Demo: Create an article ===\n"
                "print('=== Creating an Article ===')\n"
                "article = Article(title='Django Signals Guide')\n"
                "article.save()\n\n"
                "# === Demo: Update the article ===\n"
                "print('\\n=== Updating the Article ===')\n"
                "article.title = 'Django Signals Complete Guide'\n"
                "article.save()\n\n"
                "# === Demo: Delete the article ===\n"
                "print('\\n=== Deleting the Article ===')\n"
                "article.delete()\n\n"
                "print('\\n=== Summary ===')\n"
                "print('Signal order for save: pre_save -> DB write -> post_save')\n"
                "print('Signal order for delete: pre_delete -> DB delete -> post_delete')"
            ),
        )

    # ------------------------------------------------------------------
    # 4. Signal Flow Visualization (demo)
    # ------------------------------------------------------------------

    def _signals_flow_visualization(self, module):
        return ModuleContent(
            module=module,
            title="Signal Flow Visualization",
            content_type="demo",
            order=4,
            content=(
                "This visualization shows the exact order in which signals fire "
                "during model save and delete operations. Understanding this flow "
                "is critical for writing correct signal receivers that depend on "
                "database state."
            ),
            code_snippet=(
                "# Signal Flow Visualization\n"
                "# ASCII diagrams showing signal order during model operations\n\n"
                "def show_save_flow():\n"
                "    print('='*60)\n"
                "    print('  SIGNAL FLOW: model.save() (new instance)')\n"
                "    print('='*60)\n"
                "    print()\n"
                "    print('  model.save() called')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  pre_save signal sent     |  <-- instance not yet in DB')\n"
                "    print('  |  sender = ModelClass       |')\n"
                "    print('  |  instance = model object   |')\n"
                "    print('  |  created = True            |')\n"
                "    print('  +---------------------------+')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  INSERT INTO table ...     |  <-- actual DB write')\n"
                "    print('  |  instance.pk is now set    |')\n"
                "    print('  +---------------------------+')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  post_save signal sent    |  <-- instance IS in DB')\n"
                "    print('  |  sender = ModelClass       |')\n"
                "    print('  |  instance = model object   |')\n"
                "    print('  |  created = True            |')\n"
                "    print('  +---------------------------+')\n"
                "    print()\n\n"
                "def show_update_flow():\n"
                "    print('='*60)\n"
                "    print('  SIGNAL FLOW: model.save() (existing instance)')\n"
                "    print('='*60)\n"
                "    print()\n"
                "    print('  model.save() called')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  pre_save signal sent     |  <-- old data still in DB')\n"
                "    print('  |  created = False           |')\n"
                "    print('  +---------------------------+')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  UPDATE table SET ...      |  <-- DB updated')\n"
                "    print('  +---------------------------+')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  post_save signal sent    |  <-- new data in DB')\n"
                "    print('  |  created = False           |')\n"
                "    print('  +---------------------------+')\n"
                "    print()\n\n"
                "def show_delete_flow():\n"
                "    print('='*60)\n"
                "    print('  SIGNAL FLOW: model.delete()')\n"
                "    print('='*60)\n"
                "    print()\n"
                "    print('  model.delete() called')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  pre_delete signal sent   |  <-- instance still in DB')\n"
                "    print('  |  sender = ModelClass       |')\n"
                "    print('  |  instance = model object   |')\n"
                "    print('  +---------------------------+')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  DELETE FROM table ...     |  <-- row removed from DB')\n"
                "    print('  +---------------------------+')\n"
                "    print('       |')\n"
                "    print('       v')\n"
                "    print('  +---------------------------+')\n"
                "    print('  |  post_delete signal sent  |  <-- instance.pk still set')\n"
                "    print('  |  sender = ModelClass       |      but row is gone')\n"
                "    print('  |  instance = model object   |')\n"
                "    print('  +---------------------------+')\n"
                "    print()\n\n"
                "def show_key_points():\n"
                "    print('='*60)\n"
                "    print('  KEY POINTS')\n"
                "    print('='*60)\n"
                "    print()\n"
                "    print('  pre_save:')\n"
                "    print('    - Instance NOT yet saved to DB (for new objects)')\n"
                "    print('    - instance.pk may be None (auto-generated PKs)')\n"
                "    print('    - Good for: modifying fields before save')\n"
                "    print()\n"
                "    print('  post_save:')\n"
                "    print('    - Instance IS in the database')\n"
                "    print('    - instance.pk is always set')\n"
                "    print('    - \"created\" arg tells you if INSERT or UPDATE')\n"
                "    print('    - Good for: creating related objects, notifications')\n"
                "    print()\n"
                "    print('  pre_delete:')\n"
                "    print('    - Instance still exists in DB')\n"
                "    print('    - Good for: cleanup, archiving data')\n"
                "    print()\n"
                "    print('  post_delete:')\n"
                "    print('    - Row is gone from DB')\n"
                "    print('    - instance.pk is still set on the Python object')\n"
                "    print('    - Good for: cache invalidation, logging')\n\n\n"
                "show_save_flow()\n"
                "show_update_flow()\n"
                "show_delete_flow()\n"
                "show_key_points()"
            ),
        )

    # ------------------------------------------------------------------
    # 5. Custom Signals (code_example)
    # ------------------------------------------------------------------

    def _signals_custom_signals(self, module):
        return ModuleContent(
            module=module,
            title="Custom Signals",
            content_type="code_example",
            order=5,
            content=(
                "Beyond the built-in signals, Django lets you define your own "
                "signals for application-specific events. Custom signals are "
                "instances of django.dispatch.Signal.\n\n"
                "You send signals with signal.send() or signal.send_robust(). "
                "The difference: send() lets exceptions propagate (the first "
                "failing receiver stops execution), while send_robust() catches "
                "exceptions and returns them alongside results, ensuring all "
                "receivers run.\n\n"
                "Common use cases for custom signals include: order_completed, "
                "user_registered, payment_processed, and inventory_low."
            ),
            code_snippet=(
                "from django.dispatch import Signal, receiver\n\n\n"
                "# --- Define custom signals ---\n\n"
                "# Signal sent when a new user registers\n"
                "user_registered = Signal()  # provides: user, request\n\n"
                "# Signal sent when an order is completed\n"
                "order_completed = Signal()  # provides: order, user\n\n"
                "# Signal sent when a payment is processed\n"
                "payment_processed = Signal()  # provides: payment, order\n\n\n"
                "# --- Send signals with send() ---\n\n"
                "def register_user(request, username, email):\n"
                "    # ... create user logic ...\n"
                "    user = {'username': username, 'email': email}\n\n"
                "    # Notify all receivers\n"
                "    user_registered.send(\n"
                "        sender=None,  # or sender=RegisterView\n"
                "        user=user,\n"
                "        request=request,\n"
                "    )\n"
                "    return user\n\n\n"
                "# --- Send signals with send_robust() ---\n\n"
                "def complete_order(order):\n"
                "    # send_robust catches exceptions in receivers\n"
                "    results = order_completed.send_robust(\n"
                "        sender=None,\n"
                "        order=order,\n"
                "        user=order.get('user'),\n"
                "    )\n\n"
                "    # Check for errors\n"
                "    for receiver_func, response in results:\n"
                "        if isinstance(response, Exception):\n"
                "            print(f'Receiver {receiver_func.__name__} failed: {response}')\n"
                "        else:\n"
                "            print(f'Receiver {receiver_func.__name__} succeeded')\n\n\n"
                "# --- Connect receivers to custom signals ---\n\n"
                "@receiver(user_registered)\n"
                "def send_welcome_email(sender, user, **kwargs):\n"
                "    print(f'Sending welcome email to {user[\"email\"]}')\n\n\n"
                "@receiver(user_registered)\n"
                "def create_user_profile(sender, user, **kwargs):\n"
                "    print(f'Creating profile for {user[\"username\"]}')\n\n\n"
                "@receiver(order_completed)\n"
                "def send_order_confirmation(sender, order, **kwargs):\n"
                "    print(f'Order #{order[\"id\"]} confirmation sent')\n\n\n"
                "@receiver(payment_processed)\n"
                "def update_accounting(sender, payment, **kwargs):\n"
                "    print(f'Accounting updated: ${payment[\"amount\"]}')"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Receiver Patterns (code_example)
    # ------------------------------------------------------------------

    def _signals_receiver_patterns(self, module):
        return ModuleContent(
            module=module,
            title="Receiver Patterns",
            content_type="code_example",
            order=6,
            content=(
                "There are several patterns for connecting receivers to signals. "
                "Understanding these patterns helps you write clean, maintainable "
                "signal handlers.\n\n"
                "\u2022 Function receivers \u2014 The simplest pattern. A plain function "
                "decorated with @receiver.\n"
                "\u2022 Connecting to multiple signals \u2014 A single receiver can listen "
                "to several signals at once.\n"
                "\u2022 dispatch_uid \u2014 A unique string identifier that prevents the "
                "same receiver from being connected twice. This is important when "
                "your app module is imported multiple times."
            ),
            code_snippet=(
                "from django.db.models.signals import pre_save, post_save\n"
                "from django.dispatch import receiver\n\n\n"
                "# --- Pattern 1: Simple function receiver ---\n\n"
                "@receiver(post_save, sender='myapp.Article')\n"
                "def on_article_saved(sender, instance, created, **kwargs):\n"
                "    if created:\n"
                "        print(f'New article: {instance}')\n\n\n"
                "# --- Pattern 2: Connecting to multiple signals ---\n\n"
                "@receiver([pre_save, post_save], sender='myapp.Article')\n"
                "def on_article_save_event(sender, signal, instance, **kwargs):\n"
                "    signal_name = 'pre_save' if signal is pre_save else 'post_save'\n"
                "    print(f'{signal_name} fired for {instance}')\n\n\n"
                "# --- Pattern 3: Using dispatch_uid ---\n"
                "# Prevents duplicate connections if module is imported twice\n\n"
                "def on_user_saved(sender, instance, **kwargs):\n"
                "    print(f'User saved: {instance}')\n\n\n"
                "post_save.connect(\n"
                "    on_user_saved,\n"
                "    sender='auth.User',\n"
                "    dispatch_uid='unique_user_saved_handler',\n"
                ")\n\n\n"
                "# --- Pattern 4: Disconnecting a receiver ---\n\n"
                "def temporary_logger(sender, instance, **kwargs):\n"
                "    print(f'Temporary log: {instance}')\n\n\n"
                "# Connect\n"
                "post_save.connect(temporary_logger, sender='myapp.Article')\n\n"
                "# Later, disconnect when no longer needed\n"
                "post_save.disconnect(temporary_logger, sender='myapp.Article')\n\n\n"
                "# --- Pattern 5: Connecting in AppConfig.ready() ---\n"
                "# This is the RECOMMENDED place to connect signals\n\n"
                "# myapp/apps.py\n"
                "# class MyAppConfig(AppConfig):\n"
                "#     name = 'myapp'\n"
                "#\n"
                "#     def ready(self):\n"
                "#         import myapp.signals  # noqa: F401\n"
                "#\n"
                "# myapp/signals.py\n"
                "# @receiver(post_save, sender=Article)\n"
                "# def handle_article_save(sender, instance, **kwargs):\n"
                "#     ..."
            ),
        )

    # ------------------------------------------------------------------
    # 7. Practical Examples (code_example)
    # ------------------------------------------------------------------

    def _signals_practical_examples(self, module):
        return ModuleContent(
            module=module,
            title="Practical Signal Examples",
            content_type="code_example",
            order=7,
            content=(
                "Here are real-world examples of how signals are used in "
                "production Django applications. These patterns solve common "
                "problems like auto-creating related objects, sending "
                "notifications, maintaining denormalized counts, and audit "
                "logging."
            ),
            code_snippet=(
                "from django.db.models.signals import post_save, post_delete\n"
                "from django.dispatch import receiver\n"
                "from django.contrib.auth.models import User\n\n\n"
                "# --- Example 1: Auto-create user profile on registration ---\n\n"
                "@receiver(post_save, sender=User)\n"
                "def create_user_profile(sender, instance, created, **kwargs):\n"
                "    \"\"\"Automatically create a Profile when a User is created.\"\"\"\n"
                "    if created:\n"
                "        Profile.objects.create(\n"
                "            user=instance,\n"
                "            display_name=instance.username,\n"
                "        )\n\n\n"
                "# --- Example 2: Send notification on new comment ---\n\n"
                "@receiver(post_save, sender='blog.Comment')\n"
                "def notify_author_of_comment(sender, instance, created, **kwargs):\n"
                "    \"\"\"Email the article author when a new comment is posted.\"\"\"\n"
                "    if created:\n"
                "        article = instance.article\n"
                "        send_mail(\n"
                "            subject=f'New comment on \"{article.title}\"',\n"
                "            message=f'{instance.author} commented: {instance.text[:100]}',\n"
                "            from_email='noreply@example.com',\n"
                "            recipient_list=[article.author.email],\n"
                "        )\n\n\n"
                "# --- Example 3: Update denormalized comment count ---\n\n"
                "@receiver(post_save, sender='blog.Comment')\n"
                "def increment_comment_count(sender, instance, created, **kwargs):\n"
                "    if created:\n"
                "        article = instance.article\n"
                "        article.comment_count = article.comments.count()\n"
                "        article.save(update_fields=['comment_count'])\n\n\n"
                "@receiver(post_delete, sender='blog.Comment')\n"
                "def decrement_comment_count(sender, instance, **kwargs):\n"
                "    article = instance.article\n"
                "    article.comment_count = article.comments.count()\n"
                "    article.save(update_fields=['comment_count'])\n\n\n"
                "# --- Example 4: Audit logging ---\n\n"
                "@receiver(post_save, sender='inventory.Product')\n"
                "def log_product_change(sender, instance, created, **kwargs):\n"
                "    action = 'created' if created else 'updated'\n"
                "    AuditLog.objects.create(\n"
                "        model_name='Product',\n"
                "        object_id=instance.pk,\n"
                "        action=action,\n"
                "        data={'name': instance.name, 'price': str(instance.price)},\n"
                "    )\n\n\n"
                "@receiver(post_delete, sender='inventory.Product')\n"
                "def log_product_deletion(sender, instance, **kwargs):\n"
                "    AuditLog.objects.create(\n"
                "        model_name='Product',\n"
                "        object_id=instance.pk,\n"
                "        action='deleted',\n"
                "        data={'name': instance.name},\n"
                "    )"
            ),
        )

    # ------------------------------------------------------------------
    # 8. Best Practices (explanation)
    # ------------------------------------------------------------------

    def _signals_best_practices(self, module):
        return ModuleContent(
            module=module,
            title="Signal Best Practices",
            content_type="explanation",
            order=8,
            content=(
                "Signals are powerful but can make your code harder to follow "
                "if overused. Here are guidelines for using them effectively.\n\n"
                "When to use signals:\n"
                "\u2022 When you need truly decoupled components to communicate. For "
                "example, a third-party app that reacts to model changes without "
                "modifying the original app.\n"
                "\u2022 When multiple unrelated actions should happen in response to "
                "one event (e.g., creating a profile AND sending a welcome email "
                "when a user registers).\n"
                "\u2022 When you cannot modify the sender's code (e.g., reacting to "
                "Django's auth.User model saves).\n\n"
                "When to override save() instead:\n"
                "\u2022 When the logic is tightly coupled to the model. If a field "
                "should always be computed before saving, put it in save().\n"
                "\u2022 When you need access to the model's full context and the "
                "logic is part of the model's core behavior.\n"
                "\u2022 When you want the code to be easy to find. Signals are "
                "implicit \u2014 a developer reading save() won't know that a signal "
                "handler also runs.\n\n"
                "Avoiding circular imports:\n"
                "\u2022 Always connect signals in AppConfig.ready(), not at module "
                "level. This ensures all apps are loaded before signals connect.\n"
                "\u2022 Use string references for senders when possible: "
                "@receiver(post_save, sender='myapp.MyModel').\n"
                "\u2022 Keep signal handlers in a dedicated signals.py file and "
                "import it in ready().\n\n"
                "Performance considerations:\n"
                "\u2022 Signal receivers run synchronously. A slow receiver blocks "
                "the save/delete operation.\n"
                "\u2022 For heavy work (sending emails, calling APIs), offload to "
                "a task queue like Celery instead of doing it in the receiver.\n"
                "\u2022 Be careful with post_save receivers that call save() on "
                "other models \u2014 this can trigger cascading signals.\n\n"
                "Testing signals:\n"
                "\u2022 Use django.test.override_settings or temporarily disconnect "
                "signals in tests to isolate behavior.\n"
                "\u2022 The factory_boy library provides a mute_signals decorator "
                "that suppresses signals during test object creation.\n"
                "\u2022 Test that your receiver is called with the right arguments, "
                "not just that the side effect happened.\n\n"
                "Common pitfalls:\n"
                "\u2022 Duplicate connections: If your signals.py is imported more "
                "than once, receivers connect multiple times. Use dispatch_uid "
                "to prevent this.\n"
                "\u2022 Infinite loops: A post_save receiver that calls save() on "
                "the same model triggers post_save again. Guard against this "
                "with a flag or update_fields.\n"
                "\u2022 Bulk operations: Signals do NOT fire for bulk_create(), "
                "bulk_update(), or QuerySet.update(). Only individual save() "
                "and delete() calls trigger signals.\n"
                "\u2022 Transaction timing: post_save fires after the save() call "
                "but potentially before the transaction commits. Use "
                "transaction.on_commit() if you need to ensure the data is "
                "committed before acting on it."
            ),
        )

    # ==================================================================
    # Caching and Performance module (7.2)
    # ==================================================================

    def _seed_caching_module(self):
        self.stdout.write("Seeding Caching and Performance module...")

        category, created = Category.objects.get_or_create(
            slug="caching",
            defaults={
                "name": "Caching",
                "icon": "clock",
                "description": (
                    "Learn how Django's caching framework can dramatically "
                    "improve your application's performance."
                ),
                "order": 10,
            },
        )
        self.stdout.write(
            f"  Category 'Caching': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="caching-and-performance",
            defaults={
                "title": "Caching and Performance",
                "description": (
                    "Master Django's caching framework to build blazing-fast "
                    "applications. Learn about cache backends, per-view caching, "
                    "template fragment caching, the low-level cache API, and "
                    "cache invalidation strategies."
                ),
                "category": category,
                "difficulty": "advanced",
                "order": 2,
                "estimated_time": 45,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Caching and Performance': "
            f"{'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="views-and-urls").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Views and URL Patterns")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_caching_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_caching_sections(self, module):
        return [
            self._caching_what_is_caching(module),
            self._caching_backends(module),
            self._caching_performance_demo(module),
            self._caching_statistics_demo(module),
            self._caching_view_caching(module),
            self._caching_template_and_low_level(module),
            self._caching_invalidation(module),
            self._caching_best_practices(module),
        ]

    # ------------------------------------------------------------------
    # 1. What is Caching? (explanation)
    # ------------------------------------------------------------------

    def _caching_what_is_caching(self, module):
        return ModuleContent(
            module=module,
            title="What is Caching?",
            content_type="explanation",
            order=1,
            content=(
                "Caching is one of the most effective ways to improve the "
                "performance of a web application. Instead of computing the "
                "same result over and over, you store it once and serve the "
                "stored copy on subsequent requests.\n\n"
                "Django ships with a robust caching framework that lets you "
                "cache at multiple levels, from entire pages down to individual "
                "values. The framework is backend-agnostic \u2014 you can swap "
                "between Memcached, Redis, database, file-based, or in-memory "
                "caching just by changing a setting.\n\n"
                "Django supports several cache levels, each suited to different "
                "use cases:\n\n"
                "Per-site cache \u2014 Caches every page on your site. The simplest "
                "approach, enabled by adding middleware. Great for mostly-static "
                "sites but too coarse for dynamic content.\n\n"
                "Per-view cache \u2014 Caches the output of individual views using "
                "the @cache_page decorator. You control which views are cached "
                "and for how long.\n\n"
                "Template fragment cache \u2014 Caches portions of a template using "
                "the {% cache %} tag. Perfect for expensive template fragments "
                "like sidebars or navigation that don't change often.\n\n"
                "Low-level cache API \u2014 The most flexible option. You manually "
                "cache.get() and cache.set() any Python object. Use this when "
                "you need fine-grained control over what gets cached.\n\n"
                "When to cache:\n"
                "\u2022 Database queries that run frequently but change rarely.\n"
                "\u2022 Expensive computations (aggregations, reports, API calls).\n"
                "\u2022 Rendered HTML fragments that are the same for many users.\n"
                "\u2022 External API responses with rate limits.\n\n"
                "When NOT to cache:\n"
                "\u2022 Data that changes on every request (e.g., CSRF tokens).\n"
                "\u2022 User-specific content that varies per session.\n"
                "\u2022 Write-heavy operations where stale data is unacceptable."
            ),
        )

    # ------------------------------------------------------------------
    # 2. Cache Backends (code_example)
    # ------------------------------------------------------------------

    def _caching_backends(self, module):
        return ModuleContent(
            module=module,
            title="Cache Backends",
            content_type="code_example",
            order=2,
            content=(
                "Django supports several cache backends out of the box. Each "
                "backend has different performance characteristics and trade-offs. "
                "You configure them in your settings.py CACHES dictionary.\n\n"
                "\u2022 Memcached \u2014 The gold standard for production caching. "
                "Extremely fast, memory-based, supports distributed caching "
                "across multiple servers. Requires a running Memcached daemon.\n\n"
                "\u2022 Redis \u2014 Similar speed to Memcached but with richer data "
                "structures, persistence, and pub/sub. The most popular choice "
                "for modern Django apps. Requires django-redis.\n\n"
                "\u2022 Database \u2014 Stores cache data in a database table. Slower "
                "than memory-based backends but requires no extra infrastructure. "
                "Good for small sites or when you already have a fast database.\n\n"
                "\u2022 File-based \u2014 Stores each cache value as a separate file. "
                "Simple and requires no setup, but slow for high-traffic sites.\n\n"
                "\u2022 Local-memory \u2014 The default backend. Stores cache in the "
                "process's memory. Fast but not shared across processes, so it "
                "doesn't work well with multiple workers. Best for development."
            ),
            code_snippet=(
                "# settings.py - Cache Backend Configuration\n\n"
                "# === 1. Memcached Backend ===\n"
                "# Fastest option for production. Requires: pip install pymemcache\n\n"
                "CACHES = {\n"
                "    'default': {\n"
                "        'BACKEND': 'django.core.cache.backends.memcached.PyMemcacheCache',\n"
                "        'LOCATION': '127.0.0.1:11211',\n"
                "        'TIMEOUT': 300,  # 5 minutes default\n"
                "        'OPTIONS': {\n"
                "            'MAX_ENTRIES': 1000,\n"
                "        },\n"
                "    }\n"
                "}\n\n"
                "# Multiple Memcached servers (distributed):\n"
                "# CACHES = {\n"
                "#     'default': {\n"
                "#         'BACKEND': 'django.core.cache.backends.memcached.PyMemcacheCache',\n"
                "#         'LOCATION': [\n"
                "#             '172.19.26.240:11211',\n"
                "#             '172.19.26.242:11211',\n"
                "#         ],\n"
                "#     }\n"
                "# }\n\n\n"
                "# === 2. Redis Backend ===\n"
                "# Rich features + persistence. Requires: pip install django-redis\n\n"
                "CACHES = {\n"
                "    'default': {\n"
                "        'BACKEND': 'django.core.cache.backends.redis.RedisCache',\n"
                "        'LOCATION': 'redis://127.0.0.1:6379/1',\n"
                "        'TIMEOUT': 300,\n"
                "        'OPTIONS': {\n"
                "            'MAX_ENTRIES': 1000,\n"
                "        },\n"
                "    }\n"
                "}\n\n\n"
                "# === 3. Database Backend ===\n"
                "# No extra services needed. Run: python manage.py createcachetable\n\n"
                "CACHES = {\n"
                "    'default': {\n"
                "        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',\n"
                "        'LOCATION': 'django_cache_table',\n"
                "        'TIMEOUT': 300,\n"
                "    }\n"
                "}\n\n\n"
                "# === 4. File-based Backend ===\n"
                "# Simple, no setup. Good for low-traffic sites.\n\n"
                "CACHES = {\n"
                "    'default': {\n"
                "        'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',\n"
                "        'LOCATION': '/var/tmp/django_cache',\n"
                "        'TIMEOUT': 300,\n"
                "    }\n"
                "}\n\n\n"
                "# === 5. Local-memory Backend (default) ===\n"
                "# Fast but per-process only. Best for development.\n\n"
                "CACHES = {\n"
                "    'default': {\n"
                "        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',\n"
                "        'LOCATION': 'unique-snowflake',\n"
                "    }\n"
                "}\n\n\n"
                "# === Multiple cache backends ===\n"
                "# You can define several backends for different purposes.\n\n"
                "CACHES = {\n"
                "    'default': {\n"
                "        'BACKEND': 'django.core.cache.backends.redis.RedisCache',\n"
                "        'LOCATION': 'redis://127.0.0.1:6379/1',\n"
                "    },\n"
                "    'sessions': {\n"
                "        'BACKEND': 'django.core.cache.backends.redis.RedisCache',\n"
                "        'LOCATION': 'redis://127.0.0.1:6379/2',\n"
                "    },\n"
                "    'static': {\n"
                "        'BACKEND': 'django.core.cache.backends.filebased.FileBasedCache',\n"
                "        'LOCATION': '/var/tmp/django_static_cache',\n"
                "    },\n"
                "}"
            ),
        )

    # ------------------------------------------------------------------
    # 3. Performance Comparison Demo (demo)
    # ------------------------------------------------------------------

    def _caching_performance_demo(self, module):
        return ModuleContent(
            module=module,
            title="Performance Comparison Demo",
            content_type="demo",
            order=3,
            content=(
                "See the dramatic difference caching makes! This demo simulates "
                "expensive database queries with and without caching, measuring "
                "the time each approach takes. Watch how cache hits return "
                "results almost instantly compared to the original query time."
            ),
            code_snippet=(
                "# Performance Comparison Demo\n"
                "# Simulates expensive DB queries with and without caching\n\n"
                "import time\n"
                "import hashlib\n\n\n"
                "class SimpleCache:\n"
                "    \"\"\"A minimal in-memory cache for demonstration.\"\"\"\n\n"
                "    def __init__(self):\n"
                "        self._store = {}\n"
                "        self._hits = 0\n"
                "        self._misses = 0\n\n"
                "    def get(self, key):\n"
                "        if key in self._store:\n"
                "            self._hits += 1\n"
                "            return self._store[key]\n"
                "        self._misses += 1\n"
                "        return None\n\n"
                "    def set(self, key, value, timeout=None):\n"
                "        self._store[key] = value\n\n"
                "    def stats(self):\n"
                "        total = self._hits + self._misses\n"
                "        hit_rate = (self._hits / total * 100) if total else 0\n"
                "        return {\n"
                "            'hits': self._hits,\n"
                "            'misses': self._misses,\n"
                "            'hit_rate': f'{hit_rate:.1f}%',\n"
                "        }\n\n\n"
                "def expensive_query(query_id):\n"
                "    \"\"\"Simulates a slow database query (50-100ms).\"\"\"\n"
                "    data = 0\n"
                "    for i in range(80000):\n"
                "        data += i * query_id\n"
                "    return {'id': query_id, 'result': data, 'rows': 42}\n\n\n"
                "# === Run WITHOUT caching ===\n\n"
                "print('=' * 55)\n"
                "print('  WITHOUT CACHING')\n"
                "print('=' * 55)\n\n"
                "queries = [1, 2, 3, 1, 2, 1, 3, 1, 2, 3]\n"
                "no_cache_times = []\n\n"
                "for q in queries:\n"
                "    start = time.perf_counter()\n"
                "    result = expensive_query(q)\n"
                "    elapsed = (time.perf_counter() - start) * 1000\n"
                "    no_cache_times.append(elapsed)\n"
                "    print(f'  Query {q}: {elapsed:6.2f} ms  (computed)')\n\n"
                "total_no_cache = sum(no_cache_times)\n"
                "print(f'\\n  Total time: {total_no_cache:.2f} ms')\n"
                "print(f'  Queries executed: {len(queries)}')\n\n\n"
                "# === Run WITH caching ===\n\n"
                "print('\\n' + '=' * 55)\n"
                "print('  WITH CACHING')\n"
                "print('=' * 55)\n\n"
                "cache = SimpleCache()\n"
                "cache_times = []\n\n"
                "for q in queries:\n"
                "    cache_key = f'query_{q}'\n"
                "    start = time.perf_counter()\n\n"
                "    cached = cache.get(cache_key)\n"
                "    if cached is not None:\n"
                "        result = cached\n"
                "        elapsed = (time.perf_counter() - start) * 1000\n"
                "        cache_times.append(elapsed)\n"
                "        print(f'  Query {q}: {elapsed:6.2f} ms  (CACHE HIT)')\n"
                "    else:\n"
                "        result = expensive_query(q)\n"
                "        cache.set(cache_key, result)\n"
                "        elapsed = (time.perf_counter() - start) * 1000\n"
                "        cache_times.append(elapsed)\n"
                "        print(f'  Query {q}: {elapsed:6.2f} ms  (cache miss - computed)')\n\n"
                "total_cached = sum(cache_times)\n"
                "print(f'\\n  Total time: {total_cached:.2f} ms')\n"
                "print(f'  Queries executed: {len(queries)}')\n\n\n"
                "# === Summary ===\n\n"
                "print('\\n' + '=' * 55)\n"
                "print('  RESULTS')\n"
                "print('=' * 55)\n"
                "print(f'\\n  Without cache: {total_no_cache:.2f} ms')\n"
                "print(f'  With cache:    {total_cached:.2f} ms')\n"
                "if total_cached > 0:\n"
                "    speedup = total_no_cache / total_cached\n"
                "    print(f'  Speedup:       {speedup:.1f}x faster')\n"
                "stats = cache.stats()\n"
                "print(f'\\n  Cache hits:    {stats[\"hits\"]}')\n"
                "print(f'  Cache misses:  {stats[\"misses\"]}')\n"
                "print(f'  Hit rate:      {stats[\"hit_rate\"]}')"
            ),
        )

    # ------------------------------------------------------------------
    # 4. Cache Statistics Demo (demo)
    # ------------------------------------------------------------------

    def _caching_statistics_demo(self, module):
        return ModuleContent(
            module=module,
            title="Cache Statistics Demo",
            content_type="demo",
            order=4,
            content=(
                "This demo shows how to track cache hit/miss statistics, "
                "calculate hit rates, and monitor cache size. In production, "
                "monitoring these metrics helps you tune cache timeouts and "
                "identify caching opportunities."
            ),
            code_snippet=(
                "# Cache Statistics Demo\n"
                "# Tracks hits, misses, hit rate, and cache size\n\n"
                "import time\n\n\n"
                "class MonitoredCache:\n"
                "    \"\"\"Cache with built-in statistics tracking.\"\"\"\n\n"
                "    def __init__(self, max_size=100):\n"
                "        self._store = {}\n"
                "        self._max_size = max_size\n"
                "        self._hits = 0\n"
                "        self._misses = 0\n"
                "        self._sets = 0\n"
                "        self._evictions = 0\n"
                "        self._log = []\n\n"
                "    def get(self, key):\n"
                "        if key in self._store:\n"
                "            self._hits += 1\n"
                "            self._log.append(('HIT', key))\n"
                "            return self._store[key]\n"
                "        self._misses += 1\n"
                "        self._log.append(('MISS', key))\n"
                "        return None\n\n"
                "    def set(self, key, value):\n"
                "        if len(self._store) >= self._max_size and key not in self._store:\n"
                "            oldest = next(iter(self._store))\n"
                "            del self._store[oldest]\n"
                "            self._evictions += 1\n"
                "            self._log.append(('EVICT', oldest))\n"
                "        self._store[key] = value\n"
                "        self._sets += 1\n"
                "        self._log.append(('SET', key))\n\n"
                "    def delete(self, key):\n"
                "        if key in self._store:\n"
                "            del self._store[key]\n"
                "            self._log.append(('DELETE', key))\n\n"
                "    @property\n"
                "    def size(self):\n"
                "        return len(self._store)\n\n"
                "    @property\n"
                "    def hit_rate(self):\n"
                "        total = self._hits + self._misses\n"
                "        return (self._hits / total * 100) if total else 0.0\n\n"
                "    def report(self):\n"
                "        total = self._hits + self._misses\n"
                "        print(f'  Total requests:  {total}')\n"
                "        print(f'  Cache hits:      {self._hits}')\n"
                "        print(f'  Cache misses:    {self._misses}')\n"
                "        print(f'  Hit rate:        {self.hit_rate:.1f}%')\n"
                "        print(f'  Items cached:    {self.size}')\n"
                "        print(f'  Total sets:      {self._sets}')\n"
                "        print(f'  Evictions:       {self._evictions}')\n\n\n"
                "# === Simulate a web application workload ===\n\n"
                "cache = MonitoredCache(max_size=5)\n\n"
                "# Simulate page views (some pages are more popular)\n"
                "page_requests = [\n"
                "    'home', 'about', 'home', 'products', 'home',\n"
                "    'contact', 'home', 'products', 'blog', 'home',\n"
                "    'about', 'home', 'faq', 'home', 'products',\n"
                "    'pricing', 'home', 'about', 'home', 'blog',\n"
                "]\n\n"
                "print('=' * 55)\n"
                "print('  CACHE ACTIVITY LOG')\n"
                "print('=' * 55)\n"
                "print()\n\n"
                "for page in page_requests:\n"
                "    key = f'page:{page}'\n"
                "    result = cache.get(key)\n"
                "    if result is None:\n"
                "        # Simulate rendering the page\n"
                "        html = f'<html>{page} content</html>'\n"
                "        cache.set(key, html)\n"
                "        status = 'MISS -> cached'\n"
                "    else:\n"
                "        status = 'HIT'\n"
                "    print(f'  /{page:12s}  [{status}]  (size: {cache.size})')\n\n"
                "print()\n"
                "print('=' * 55)\n"
                "print('  CACHE STATISTICS')\n"
                "print('=' * 55)\n"
                "print()\n"
                "cache.report()\n\n"
                "# Show hit rate progression\n"
                "print()\n"
                "print('=' * 55)\n"
                "print('  HIT RATE OVER TIME')\n"
                "print('=' * 55)\n"
                "print()\n\n"
                "running_hits = 0\n"
                "running_total = 0\n"
                "for action, key in cache._log:\n"
                "    if action in ('HIT', 'MISS'):\n"
                "        running_total += 1\n"
                "        if action == 'HIT':\n"
                "            running_hits += 1\n"
                "        rate = running_hits / running_total * 100\n"
                "        bar_len = int(rate / 5)\n"
                "        bar = '\\u2588' * bar_len + '\\u2591' * (20 - bar_len)\n"
                "        print(f'  Request {running_total:2d}: {bar} {rate:5.1f}%')"
            ),
        )

    # ------------------------------------------------------------------
    # 5. Per-View Caching (code_example)
    # ------------------------------------------------------------------

    def _caching_view_caching(self, module):
        return ModuleContent(
            module=module,
            title="Per-View Caching",
            content_type="code_example",
            order=5,
            content=(
                "Per-view caching lets you cache the entire output of a view "
                "for a specified duration. This is the easiest way to add "
                "caching to existing views without changing their logic.\n\n"
                "\u2022 @cache_page(timeout) \u2014 Caches the view's response for "
                "the given number of seconds.\n"
                "\u2022 @cache_control() \u2014 Sets Cache-Control HTTP headers to "
                "control browser and proxy caching.\n"
                "\u2022 @vary_on_headers() \u2014 Tells the cache to store separate "
                "versions based on request headers (e.g., language, cookies).\n"
                "\u2022 @vary_on_cookie \u2014 Shortcut for varying on the Cookie header, "
                "useful for user-specific cached pages."
            ),
            code_snippet=(
                "from django.views.decorators.cache import cache_page, cache_control\n"
                "from django.views.decorators.vary import vary_on_headers, vary_on_cookie\n"
                "from django.utils.decorators import method_decorator\n"
                "from django.views.generic import ListView, DetailView\n\n\n"
                "# === 1. Basic per-view caching ===\n\n"
                "@cache_page(60 * 15)  # Cache for 15 minutes\n"
                "def product_list(request):\n"
                "    products = Product.objects.all()\n"
                "    return render(request, 'products/list.html', {\n"
                "        'products': products,\n"
                "    })\n\n\n"
                "# === 2. Cache with custom key prefix ===\n\n"
                "@cache_page(60 * 60, key_prefix='blog')  # 1 hour, prefixed\n"
                "def blog_index(request):\n"
                "    posts = Post.objects.published()\n"
                "    return render(request, 'blog/index.html', {'posts': posts})\n\n\n"
                "# === 3. Cache control headers ===\n\n"
                "@cache_control(max_age=3600, public=True)\n"
                "def static_page(request, slug):\n"
                "    page = get_object_or_404(Page, slug=slug)\n"
                "    return render(request, 'pages/detail.html', {'page': page})\n\n\n"
                "@cache_control(private=True, no_cache=True)\n"
                "def dashboard(request):\n"
                "    # Never cache user dashboards in shared caches\n"
                "    return render(request, 'dashboard.html')\n\n\n"
                "# === 4. Vary on headers ===\n\n"
                "@vary_on_headers('Accept-Language')\n"
                "@cache_page(60 * 30)  # 30 minutes\n"
                "def localized_page(request):\n"
                "    # Separate cache entry per language\n"
                "    return render(request, 'page.html')\n\n\n"
                "@vary_on_cookie\n"
                "@cache_page(60 * 15)\n"
                "def user_specific_page(request):\n"
                "    # Separate cache entry per user cookie\n"
                "    return render(request, 'user_page.html')\n\n\n"
                "# === 5. Caching class-based views ===\n\n"
                "@method_decorator(cache_page(60 * 15), name='dispatch')\n"
                "class ProductListView(ListView):\n"
                "    model = Product\n"
                "    template_name = 'products/list.html'\n\n\n"
                "# === 6. Caching in URL configuration ===\n\n"
                "# urls.py\n"
                "from django.views.decorators.cache import cache_page\n\n"
                "urlpatterns = [\n"
                "    path('products/',\n"
                "         cache_page(60 * 15)(ProductListView.as_view()),\n"
                "         name='product-list'),\n"
                "]"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Template Fragment & Low-Level Cache API (code_example)
    # ------------------------------------------------------------------

    def _caching_template_and_low_level(self, module):
        return ModuleContent(
            module=module,
            title="Template Fragment & Low-Level Cache API",
            content_type="code_example",
            order=6,
            content=(
                "Template fragment caching lets you cache expensive parts of "
                "a template without caching the entire page. The low-level "
                "cache API gives you direct access to the cache for storing "
                "any picklable Python object.\n\n"
                "Template fragment caching uses the {% cache %} template tag. "
                "You specify a timeout, a unique fragment name, and optional "
                "vary-on arguments.\n\n"
                "The low-level API provides these core methods:\n"
                "\u2022 cache.get(key, default=None) \u2014 Retrieve a value.\n"
                "\u2022 cache.set(key, value, timeout) \u2014 Store a value.\n"
                "\u2022 cache.delete(key) \u2014 Remove a value.\n"
                "\u2022 cache.get_or_set(key, default, timeout) \u2014 Get a value or "
                "set it if missing. The default can be a callable.\n"
                "\u2022 cache.get_many(keys) / cache.set_many(mapping) \u2014 Batch "
                "operations for efficiency.\n"
                "\u2022 cache.incr(key) / cache.decr(key) \u2014 Atomic increment "
                "and decrement."
            ),
            code_snippet=(
                "# === Template Fragment Caching ===\n"
                "# In your Django template:\n\n"
                "# {% load cache %}\n"
                "#\n"
                "# {# Cache the sidebar for 15 minutes #}\n"
                "# {% cache 900 sidebar %}\n"
                "#     <div class=\"sidebar\">\n"
                "#         {% for category in categories %}\n"
                "#             <a href=\"{{ category.url }}\">{{ category.name }}</a>\n"
                "#         {% endfor %}\n"
                "#     </div>\n"
                "# {% endcache %}\n"
                "#\n"
                "# {# Cache per user (vary on user id) #}\n"
                "# {% cache 900 user_panel request.user.id %}\n"
                "#     <div class=\"user-panel\">\n"
                "#         Welcome, {{ request.user.username }}!\n"
                "#         You have {{ notification_count }} notifications.\n"
                "#     </div>\n"
                "# {% endcache %}\n"
                "#\n"
                "# {# Cache with a dynamic timeout from settings #}\n"
                "# {% cache my_timeout navigation request.user.id %}\n"
                "#     ... navigation content ...\n"
                "# {% endcache %}\n\n\n"
                "# === Low-Level Cache API ===\n\n"
                "from django.core.cache import cache\n\n\n"
                "# --- Basic get / set / delete ---\n\n"
                "# Store a value for 5 minutes\n"
                "cache.set('my_key', 'my_value', timeout=300)\n\n"
                "# Retrieve it\n"
                "value = cache.get('my_key')          # 'my_value'\n"
                "value = cache.get('missing', 'default')  # 'default'\n\n"
                "# Delete it\n"
                "cache.delete('my_key')\n\n\n"
                "# --- get_or_set: atomic get-or-compute ---\n\n"
                "def compute_expensive_stats():\n"
                "    # Imagine a slow aggregation query here\n"
                "    return {'users': 1000, 'orders': 5000}\n\n\n"
                "# If 'stats' is not cached, call the function and cache the result\n"
                "stats = cache.get_or_set('stats', compute_expensive_stats, timeout=600)\n\n\n"
                "# --- Batch operations ---\n\n"
                "cache.set_many({\n"
                "    'key1': 'value1',\n"
                "    'key2': 'value2',\n"
                "    'key3': 'value3',\n"
                "}, timeout=300)\n\n"
                "results = cache.get_many(['key1', 'key2', 'key3'])\n"
                "# {'key1': 'value1', 'key2': 'value2', 'key3': 'value3'}\n\n"
                "cache.delete_many(['key1', 'key2', 'key3'])\n\n\n"
                "# --- Atomic increment / decrement ---\n\n"
                "cache.set('page_views', 0)\n"
                "cache.incr('page_views')      # 1\n"
                "cache.incr('page_views', 10)  # 11\n"
                "cache.decr('page_views', 5)   # 6\n\n\n"
                "# --- Practical example: rate limiting ---\n\n"
                "def is_rate_limited(user_id, limit=100, window=3600):\n"
                "    key = f'rate_limit:{user_id}'\n"
                "    requests = cache.get(key, 0)\n"
                "    if requests >= limit:\n"
                "        return True\n"
                "    cache.set(key, requests + 1, timeout=window)\n"
                "    return False"
            ),
        )

    # ------------------------------------------------------------------
    # 7. Cache Invalidation (code_example)
    # ------------------------------------------------------------------

    def _caching_invalidation(self, module):
        return ModuleContent(
            module=module,
            title="Cache Invalidation Strategies",
            content_type="code_example",
            order=7,
            content=(
                "Cache invalidation is one of the hardest problems in computer "
                "science. When your data changes, you need to ensure the cache "
                "reflects those changes. Django provides several strategies:\n\n"
                "\u2022 Time-based expiry \u2014 The simplest approach. Set a timeout "
                "and let entries expire naturally. Works well when slightly "
                "stale data is acceptable.\n\n"
                "\u2022 Manual invalidation \u2014 Explicitly delete cache entries when "
                "the underlying data changes. Precise but requires discipline.\n\n"
                "\u2022 Signal-based invalidation \u2014 Use Django signals to "
                "automatically invalidate cache when models are saved or "
                "deleted. Combines the best of both worlds.\n\n"
                "\u2022 Versioned keys \u2014 Instead of deleting old entries, change "
                "the cache key (e.g., by incrementing a version number). The "
                "old entry expires naturally while the new key fetches fresh data."
            ),
            code_snippet=(
                "from django.core.cache import cache\n"
                "from django.db.models.signals import post_save, post_delete\n"
                "from django.dispatch import receiver\n\n\n"
                "# === 1. Time-based expiry ===\n\n"
                "# Data expires after 5 minutes automatically\n"
                "cache.set('product_list', products, timeout=300)\n\n"
                "# Use None for the default timeout from settings\n"
                "cache.set('stats', stats, timeout=None)\n\n"
                "# Use 0 to cache forever (until manually invalidated)\n"
                "cache.set('site_config', config, timeout=0)\n\n\n"
                "# === 2. Manual invalidation ===\n\n"
                "def update_product(product_id, data):\n"
                "    product = Product.objects.get(id=product_id)\n"
                "    for key, value in data.items():\n"
                "        setattr(product, key, value)\n"
                "    product.save()\n\n"
                "    # Invalidate related cache entries\n"
                "    cache.delete(f'product:{product_id}')\n"
                "    cache.delete('product_list')\n"
                "    cache.delete(f'category:{product.category_id}:products')\n\n\n"
                "def delete_product(product_id):\n"
                "    product = Product.objects.get(id=product_id)\n"
                "    category_id = product.category_id\n"
                "    product.delete()\n\n"
                "    # Clean up all related cache entries\n"
                "    cache.delete_many([\n"
                "        f'product:{product_id}',\n"
                "        'product_list',\n"
                "        f'category:{category_id}:products',\n"
                "        'product_count',\n"
                "    ])\n\n\n"
                "# === 3. Signal-based invalidation ===\n\n"
                "@receiver(post_save, sender='shop.Product')\n"
                "def invalidate_product_cache_on_save(sender, instance, **kwargs):\n"
                "    \"\"\"Clear product caches whenever a product is saved.\"\"\"\n"
                "    cache.delete(f'product:{instance.pk}')\n"
                "    cache.delete('product_list')\n"
                "    cache.delete(f'category:{instance.category_id}:products')\n\n\n"
                "@receiver(post_delete, sender='shop.Product')\n"
                "def invalidate_product_cache_on_delete(sender, instance, **kwargs):\n"
                "    \"\"\"Clear product caches whenever a product is deleted.\"\"\"\n"
                "    cache.delete(f'product:{instance.pk}')\n"
                "    cache.delete('product_list')\n"
                "    cache.delete(f'category:{instance.category_id}:products')\n\n\n"
                "# === 4. Versioned cache keys ===\n\n"
                "def get_cache_version(key):\n"
                "    \"\"\"Get the current version number for a cache key group.\"\"\"\n"
                "    version = cache.get(f'{key}:version')\n"
                "    if version is None:\n"
                "        version = 1\n"
                "        cache.set(f'{key}:version', version, timeout=None)\n"
                "    return version\n\n\n"
                "def increment_cache_version(key):\n"
                "    \"\"\"Bump the version, effectively invalidating all old entries.\"\"\"\n"
                "    try:\n"
                "        return cache.incr(f'{key}:version')\n"
                "    except ValueError:\n"
                "        cache.set(f'{key}:version', 1, timeout=None)\n"
                "        return 1\n\n\n"
                "def get_versioned(key, compute_fn, timeout=300):\n"
                "    \"\"\"Get a value using versioned cache keys.\"\"\"\n"
                "    version = get_cache_version(key)\n"
                "    versioned_key = f'{key}:v{version}'\n"
                "    value = cache.get(versioned_key)\n"
                "    if value is None:\n"
                "        value = compute_fn()\n"
                "        cache.set(versioned_key, value, timeout=timeout)\n"
                "    return value\n\n\n"
                "# Usage:\n"
                "# products = get_versioned('product_list', lambda: list(Product.objects.all()))\n"
                "#\n"
                "# When data changes, bump the version:\n"
                "# increment_cache_version('product_list')\n"
                "# Next read will compute fresh data with a new key."
            ),
        )

    # ------------------------------------------------------------------
    # 8. Caching Best Practices (explanation)
    # ------------------------------------------------------------------

    def _caching_best_practices(self, module):
        return ModuleContent(
            module=module,
            title="Caching Best Practices",
            content_type="explanation",
            order=8,
            content=(
                "Cache key design:\n"
                "\u2022 Use a consistent naming convention, e.g., "
                "app:model:id:field or app:view_name:params.\n"
                "\u2022 Include a version or deployment hash in your key prefix "
                "so that deploys automatically invalidate stale entries.\n"
                "\u2022 Keep keys short \u2014 long keys waste memory and some backends "
                "have key length limits (Memcached: 250 bytes).\n"
                "\u2022 Use cache.make_key() or django.utils.cache to generate "
                "consistent keys.\n\n"
                "The thundering herd problem:\n"
                "\u2022 When a popular cache entry expires, many requests may try "
                "to recompute it simultaneously, overwhelming the database.\n"
                "\u2022 Solution 1: Stale-while-revalidate \u2014 serve the stale value "
                "while one request recomputes in the background.\n"
                "\u2022 Solution 2: Lock-based recomputation \u2014 use a cache lock so "
                "only one request recomputes while others wait or get stale data.\n"
                "\u2022 Solution 3: Preemptive refresh \u2014 refresh the cache before "
                "it expires using a background task (Celery).\n\n"
                "Cache warming:\n"
                "\u2022 After a deploy or cache flush, your cache is empty and the "
                "first wave of requests hits the database hard.\n"
                "\u2022 Write a management command or Celery task that pre-populates "
                "the cache with frequently accessed data.\n"
                "\u2022 Example: python manage.py warm_cache could pre-fetch the "
                "home page, popular products, and site configuration.\n\n"
                "Monitoring:\n"
                "\u2022 Track hit rate, miss rate, and eviction rate over time.\n"
                "\u2022 A dropping hit rate may mean your timeout is too short or "
                "your cache is too small.\n"
                "\u2022 A high eviction rate means the cache is full \u2014 increase "
                "MAX_ENTRIES or add more memory.\n"
                "\u2022 Use django-debug-toolbar's cache panel during development "
                "to see every cache operation per request.\n"
                "\u2022 In production, export metrics to Prometheus/Grafana or "
                "use your cache backend's built-in stats (Redis INFO, "
                "Memcached stats).\n\n"
                "Common mistakes:\n"
                "\u2022 Caching too aggressively \u2014 users see stale data and file "
                "bug reports. Start with short timeouts and increase.\n"
                "\u2022 Not invalidating on writes \u2014 always clear related cache "
                "entries when data changes.\n"
                "\u2022 Caching None or empty results \u2014 this can mask bugs. "
                "Consider whether 'no data' should be cached.\n"
                "\u2022 Ignoring cache stampedes \u2014 popular keys need protection "
                "against thundering herd.\n"
                "\u2022 Using the cache as a primary data store \u2014 caches are "
                "ephemeral. Always have a fallback to the database."
            ),
        )

    # ==================================================================
    # Testing and Test-Driven Development module (7.3)
    # ==================================================================

    def _seed_testing_module(self):
        self.stdout.write("Seeding Testing and TDD module...")

        category, created = Category.objects.get_or_create(
            slug="testing",
            defaults={
                "name": "Testing",
                "icon": "beaker",
                "description": (
                    "Learn how to write and run tests for Django applications "
                    "using Django's testing framework and best practices."
                ),
                "order": 11,
            },
        )
        self.stdout.write(
            f"  Category 'Testing': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="testing-and-tdd",
            defaults={
                "title": "Testing and Test-Driven Development",
                "description": (
                    "Master Django's testing framework to write reliable, "
                    "maintainable tests. Learn about TestCase, the test client, "
                    "fixtures, mocking, and coverage analysis to build "
                    "confidence in your code."
                ),
                "category": category,
                "difficulty": "advanced",
                "order": 3,
                "estimated_time": 50,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Testing and TDD': "
            f"{'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="views-and-urls").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Views and URL Patterns")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_testing_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_testing_sections(self, module):
        return [
            self._testing_what_is_testing(module),
            self._testing_test_client_fixtures(module),
            self._testing_runner_demo(module),
            self._testing_model_tests(module),
            self._testing_view_tests(module),
            self._testing_api_tests(module),
            self._testing_mocking(module),
            self._testing_coverage_demo(module),
        ]

    # ------------------------------------------------------------------
    # 1. What is Django Testing? (explanation)
    # ------------------------------------------------------------------

    def _testing_what_is_testing(self, module):
        return ModuleContent(
            module=module,
            title="What is Django Testing?",
            content_type="explanation",
            order=1,
            content=(
                "Django has a built-in testing framework based on Python's "
                "unittest module. It provides tools specifically designed for "
                "testing web applications, including a test client for "
                "simulating HTTP requests and a test runner that manages "
                "database setup and teardown.\n\n"
                "The core of Django testing is django.test.TestCase. It "
                "extends Python's unittest.TestCase with Django-specific "
                "features:\n\n"
                "Test database \u2014 Django creates a separate test database for "
                "each test run. Every TestCase wraps its tests in a "
                "transaction that is rolled back after each test method, so "
                "tests are isolated from each other and never pollute your "
                "real database.\n\n"
                "Test discovery \u2014 Django's test runner automatically finds "
                "tests in any file matching the pattern test*.py within your "
                "apps. You can run all tests with 'python manage.py test' or "
                "target specific apps, modules, or test methods.\n\n"
                "setUp and tearDown \u2014 These methods run before and after each "
                "test method respectively. Use setUp to create objects your "
                "tests need, and tearDown for cleanup. There are also "
                "setUpClass and tearDownClass for expensive setup that should "
                "happen once per test class.\n\n"
                "setUpTestData \u2014 A Django-specific classmethod that creates "
                "test data once for the entire TestCase class. Unlike setUp, "
                "it runs only once and wraps the data in a transaction, making "
                "it much faster for read-only test data.\n\n"
                "Django provides several TestCase variants:\n"
                "\u2022 TestCase \u2014 The standard choice. Wraps each test in a "
                "transaction for isolation. Supports the test client.\n"
                "\u2022 TransactionTestCase \u2014 Does not wrap tests in transactions. "
                "Use when you need to test transaction behavior explicitly.\n"
                "\u2022 SimpleTestCase \u2014 For tests that don't need database access. "
                "Faster because it skips database setup.\n"
                "\u2022 LiveServerTestCase \u2014 Starts a real Django server in a "
                "background thread. Use with Selenium for browser testing.\n\n"
                "Running tests:\n"
                "1. python manage.py test \u2014 Run all tests in the project.\n"
                "2. python manage.py test myapp \u2014 Run tests for one app.\n"
                "3. python manage.py test myapp.tests.TestModel \u2014 Run one class.\n"
                "4. python manage.py test myapp.tests.TestModel.test_create \u2014 "
                "Run one method.\n"
                "5. python manage.py test --verbosity=2 \u2014 Show detailed output.\n"
                "6. python manage.py test --parallel \u2014 Run tests in parallel "
                "for speed."
            ),
        )

    # ------------------------------------------------------------------
    # 2. Test Client and Fixtures (code_example)
    # ------------------------------------------------------------------

    def _testing_test_client_fixtures(self, module):
        return ModuleContent(
            module=module,
            title="Test Client and Fixtures",
            content_type="code_example",
            order=2,
            content=(
                "Django's test client lets you simulate HTTP requests without "
                "running a real server. It handles URL resolution, middleware, "
                "template rendering, and returns a response object you can "
                "inspect.\n\n"
                "\u2022 self.client \u2014 Available on every TestCase. Simulates a "
                "browser session with cookie support.\n"
                "\u2022 RequestFactory \u2014 Creates request objects directly, "
                "bypassing middleware. Useful for testing views in isolation.\n\n"
                "Fixtures provide test data. Django supports several approaches:\n"
                "\u2022 JSON/YAML fixtures \u2014 Static data files loaded with "
                "the fixtures class attribute.\n"
                "\u2022 setUpTestData \u2014 Create objects in Python, shared across "
                "all tests in the class.\n"
                "\u2022 factory_boy \u2014 A third-party library that generates test "
                "objects with sensible defaults and customizable attributes."
            ),
            code_snippet=(
                "from django.test import TestCase, RequestFactory\n"
                "from django.contrib.auth.models import User\n"
                "from django.urls import reverse\n\n\n"
                "# === 1. Using the Test Client ===\n\n"
                "class ArticleViewTests(TestCase):\n"
                "    @classmethod\n"
                "    def setUpTestData(cls):\n"
                "        cls.user = User.objects.create_user(\n"
                "            username='testuser', password='testpass123'\n"
                "        )\n\n"
                "    def test_article_list_returns_200(self):\n"
                "        response = self.client.get(reverse('article-list'))\n"
                "        self.assertEqual(response.status_code, 200)\n"
                "        self.assertTemplateUsed(response, 'articles/list.html')\n\n"
                "    def test_create_article_requires_login(self):\n"
                "        response = self.client.get(reverse('article-create'))\n"
                "        self.assertEqual(response.status_code, 302)  # Redirect to login\n\n"
                "    def test_create_article_authenticated(self):\n"
                "        self.client.login(username='testuser', password='testpass123')\n"
                "        response = self.client.post(reverse('article-create'), {\n"
                "            'title': 'Test Article',\n"
                "            'content': 'Some content here.',\n"
                "        })\n"
                "        self.assertEqual(response.status_code, 302)  # Redirect on success\n"
                "        self.assertTrue(Article.objects.filter(title='Test Article').exists())\n\n"
                "    def test_json_api_endpoint(self):\n"
                "        response = self.client.get(\n"
                "            reverse('article-api'),\n"
                "            content_type='application/json',\n"
                "        )\n"
                "        self.assertEqual(response.status_code, 200)\n"
                "        data = response.json()\n"
                "        self.assertIn('articles', data)\n\n\n"
                "# === 2. Using RequestFactory ===\n\n"
                "class ArticleViewUnitTests(TestCase):\n"
                "    def setUp(self):\n"
                "        self.factory = RequestFactory()\n"
                "        self.user = User.objects.create_user(\n"
                "            username='testuser', password='testpass123'\n"
                "        )\n\n"
                "    def test_article_list_view_directly(self):\n"
                "        request = self.factory.get('/articles/')\n"
                "        request.user = self.user\n"
                "        response = article_list_view(request)\n"
                "        self.assertEqual(response.status_code, 200)\n\n\n"
                "# === 3. JSON Fixtures ===\n\n"
                "# fixtures/articles.json\n"
                "# [\n"
                "#   {\n"
                "#     \"model\": \"blog.article\",\n"
                "#     \"pk\": 1,\n"
                "#     \"fields\": {\n"
                "#       \"title\": \"Test Article\",\n"
                "#       \"content\": \"Test content\",\n"
                "#       \"author\": 1\n"
                "#     }\n"
                "#   }\n"
                "# ]\n\n"
                "class ArticleFixtureTests(TestCase):\n"
                "    fixtures = ['articles.json']\n\n"
                "    def test_fixture_loaded(self):\n"
                "        self.assertEqual(Article.objects.count(), 1)\n\n\n"
                "# === 4. factory_boy (third-party) ===\n\n"
                "# import factory\n"
                "# from blog.models import Article\n"
                "#\n"
                "# class ArticleFactory(factory.django.DjangoModelFactory):\n"
                "#     class Meta:\n"
                "#         model = Article\n"
                "#\n"
                "#     title = factory.Sequence(lambda n: f'Article {n}')\n"
                "#     content = factory.Faker('paragraph')\n"
                "#     author = factory.SubFactory(UserFactory)\n"
                "#\n"
                "# # Usage in tests:\n"
                "# article = ArticleFactory()  # Creates with defaults\n"
                "# article = ArticleFactory(title='Custom Title')  # Override fields\n"
                "# articles = ArticleFactory.create_batch(10)  # Create many"
            ),
        )

    # ------------------------------------------------------------------
    # 3. Interactive Test Runner Demo (demo)
    # ------------------------------------------------------------------

    def _testing_runner_demo(self, module):
        return ModuleContent(
            module=module,
            title="Interactive Test Runner Demo",
            content_type="demo",
            order=3,
            content=(
                "See how a test runner works! This demo simulates Django's "
                "test runner in pure Python. It discovers test classes, runs "
                "each test method, captures pass/fail results, and displays "
                "a summary with timing information \u2014 just like the real "
                "'python manage.py test' command."
            ),
            code_snippet=(
                "# Interactive Test Runner Demo\n"
                "# Simulates Django's test runner in pure Python\n\n"
                "import time\n"
                "import traceback\n\n\n"
                "class TestResult:\n"
                "    \"\"\"Collects results from running tests.\"\"\"\n\n"
                "    def __init__(self):\n"
                "        self.successes = []\n"
                "        self.failures = []\n"
                "        self.errors = []\n"
                "        self.skipped = []\n\n"
                "    @property\n"
                "    def total(self):\n"
                "        return (\n"
                "            len(self.successes) + len(self.failures)\n"
                "            + len(self.errors) + len(self.skipped)\n"
                "        )\n\n"
                "    @property\n"
                "    def passed(self):\n"
                "        return len(self.failures) == 0 and len(self.errors) == 0\n\n\n"
                "class SimpleTestCase:\n"
                "    \"\"\"Base test case with setUp/tearDown and assertions.\"\"\"\n\n"
                "    def setUp(self):\n"
                "        pass\n\n"
                "    def tearDown(self):\n"
                "        pass\n\n"
                "    def assertEqual(self, a, b, msg=None):\n"
                "        if a != b:\n"
                "            raise AssertionError(\n"
                "                msg or f'{a!r} != {b!r}'\n"
                "            )\n\n"
                "    def assertTrue(self, expr, msg=None):\n"
                "        if not expr:\n"
                "            raise AssertionError(msg or f'{expr!r} is not True')\n\n"
                "    def assertIn(self, member, container, msg=None):\n"
                "        if member not in container:\n"
                "            raise AssertionError(\n"
                "                msg or f'{member!r} not found in {container!r}'\n"
                "            )\n\n"
                "    def assertRaises(self, exc_type, func, *args):\n"
                "        try:\n"
                "            func(*args)\n"
                "            raise AssertionError(\n"
                "                f'{exc_type.__name__} not raised'\n"
                "            )\n"
                "        except exc_type:\n"
                "            pass\n\n\n"
                "class TestRunner:\n"
                "    \"\"\"Discovers and runs test methods.\"\"\"\n\n"
                "    def run(self, test_classes):\n"
                "        result = TestResult()\n"
                "        start_time = time.perf_counter()\n\n"
                "        print('Creating test database...')\n"
                "        print()\n\n"
                "        for cls in test_classes:\n"
                "            methods = [\n"
                "                m for m in sorted(dir(cls))\n"
                "                if m.startswith('test_')\n"
                "            ]\n"
                "            for method_name in methods:\n"
                "                instance = cls()\n"
                "                test_id = f'{cls.__name__}.{method_name}'\n"
                "                t0 = time.perf_counter()\n"
                "                try:\n"
                "                    instance.setUp()\n"
                "                    getattr(instance, method_name)()\n"
                "                    instance.tearDown()\n"
                "                    elapsed = (time.perf_counter() - t0) * 1000\n"
                "                    result.successes.append((test_id, elapsed))\n"
                "                    print(f'  \\u2713 {test_id} ({elapsed:.1f}ms)')\n"
                "                except AssertionError as e:\n"
                "                    elapsed = (time.perf_counter() - t0) * 1000\n"
                "                    result.failures.append((test_id, str(e), elapsed))\n"
                "                    print(f'  \\u2717 {test_id} FAIL ({elapsed:.1f}ms)')\n"
                "                except Exception as e:\n"
                "                    elapsed = (time.perf_counter() - t0) * 1000\n"
                "                    result.errors.append((test_id, str(e), elapsed))\n"
                "                    print(f'  E {test_id} ERROR ({elapsed:.1f}ms)')\n\n"
                "        total_time = time.perf_counter() - start_time\n"
                "        self._print_summary(result, total_time)\n"
                "        return result\n\n"
                "    def _print_summary(self, result, total_time):\n"
                "        print()\n"
                "        print('=' * 55)\n\n"
                "        if result.failures:\n"
                "            print('FAILURES:')\n"
                "            for test_id, msg, _ in result.failures:\n"
                "                print(f'  {test_id}')\n"
                "                print(f'    AssertionError: {msg}')\n"
                "            print()\n\n"
                "        if result.errors:\n"
                "            print('ERRORS:')\n"
                "            for test_id, msg, _ in result.errors:\n"
                "                print(f'  {test_id}')\n"
                "                print(f'    {msg}')\n"
                "            print()\n\n"
                "        print(f'Ran {result.total} tests in {total_time:.3f}s')\n"
                "        print()\n\n"
                "        if result.passed:\n"
                "            print('OK')\n"
                "        else:\n"
                "            parts = []\n"
                "            if result.failures:\n"
                "                parts.append(f'failures={len(result.failures)}')\n"
                "            if result.errors:\n"
                "                parts.append(f'errors={len(result.errors)}')\n"
                "            print(f'FAILED ({\", \".join(parts)})')\n\n"
                "        print()\n"
                "        print('Destroying test database...')\n\n\n"
                "# === Define sample test classes ===\n\n"
                "class TestMathOperations(SimpleTestCase):\n"
                "    def test_addition(self):\n"
                "        self.assertEqual(2 + 2, 4)\n\n"
                "    def test_subtraction(self):\n"
                "        self.assertEqual(10 - 3, 7)\n\n"
                "    def test_multiplication(self):\n"
                "        self.assertEqual(3 * 4, 12)\n\n"
                "    def test_division(self):\n"
                "        self.assertEqual(10 / 2, 5.0)\n\n"
                "    def test_integer_division(self):\n"
                "        self.assertEqual(7 // 2, 3)\n\n\n"
                "class TestStringOperations(SimpleTestCase):\n"
                "    def setUp(self):\n"
                "        self.greeting = 'Hello, Django!'\n\n"
                "    def test_upper(self):\n"
                "        self.assertEqual(self.greeting.upper(), 'HELLO, DJANGO!')\n\n"
                "    def test_contains(self):\n"
                "        self.assertIn('Django', self.greeting)\n\n"
                "    def test_split(self):\n"
                "        parts = self.greeting.split(', ')\n"
                "        self.assertEqual(len(parts), 2)\n\n"
                "    def test_strip(self):\n"
                "        padded = '  hello  '\n"
                "        self.assertEqual(padded.strip(), 'hello')\n\n\n"
                "class TestListOperations(SimpleTestCase):\n"
                "    def setUp(self):\n"
                "        self.items = [3, 1, 4, 1, 5, 9]\n\n"
                "    def test_length(self):\n"
                "        self.assertEqual(len(self.items), 6)\n\n"
                "    def test_sort(self):\n"
                "        sorted_items = sorted(self.items)\n"
                "        self.assertEqual(sorted_items, [1, 1, 3, 4, 5, 9])\n\n"
                "    def test_contains(self):\n"
                "        self.assertIn(5, self.items)\n\n"
                "    def test_deliberate_failure(self):\n"
                "        # This test will FAIL to show failure output\n"
                "        self.assertEqual(sum(self.items), 99)\n\n\n"
                "# === Run the tests ===\n\n"
                "runner = TestRunner()\n"
                "runner.run([\n"
                "    TestMathOperations,\n"
                "    TestStringOperations,\n"
                "    TestListOperations,\n"
                "])"
            ),
        )

    # ------------------------------------------------------------------
    # 4. Testing Models (code_example)
    # ------------------------------------------------------------------

    def _testing_model_tests(self, module):
        return ModuleContent(
            module=module,
            title="Testing Models",
            content_type="code_example",
            order=4,
            content=(
                "Model tests verify that your data layer works correctly. "
                "Test field validation, custom methods, model constraints, "
                "and signals. Model tests are the foundation of your test "
                "suite because everything else depends on correct data.\n\n"
                "\u2022 Field validation \u2014 Ensure required fields are enforced, "
                "max_length is respected, and choices are validated.\n"
                "\u2022 Custom methods \u2014 Test any methods you add to your model, "
                "including __str__, get_absolute_url, and business logic.\n"
                "\u2022 Constraints \u2014 Test unique_together, CheckConstraint, and "
                "UniqueConstraint to ensure data integrity.\n"
                "\u2022 Signals \u2014 Verify that post_save and post_delete handlers "
                "create or clean up related objects."
            ),
            code_snippet=(
                "from django.test import TestCase\n"
                "from django.core.exceptions import ValidationError\n"
                "from django.db import IntegrityError\n"
                "from django.contrib.auth.models import User\n\n\n"
                "# === 1. Testing field validation ===\n\n"
                "class ArticleModelTests(TestCase):\n"
                "    @classmethod\n"
                "    def setUpTestData(cls):\n"
                "        cls.user = User.objects.create_user(\n"
                "            username='author', password='testpass123'\n"
                "        )\n\n"
                "    def test_create_article(self):\n"
                "        article = Article.objects.create(\n"
                "            title='Test Article',\n"
                "            content='Some content',\n"
                "            author=self.user,\n"
                "        )\n"
                "        self.assertEqual(article.title, 'Test Article')\n"
                "        self.assertIsNotNone(article.pk)\n\n"
                "    def test_title_max_length(self):\n"
                "        article = Article(\n"
                "            title='x' * 201,  # Exceeds max_length=200\n"
                "            content='content',\n"
                "            author=self.user,\n"
                "        )\n"
                "        with self.assertRaises(ValidationError):\n"
                "            article.full_clean()\n\n"
                "    def test_blank_title_rejected(self):\n"
                "        article = Article(\n"
                "            title='',\n"
                "            content='content',\n"
                "            author=self.user,\n"
                "        )\n"
                "        with self.assertRaises(ValidationError):\n"
                "            article.full_clean()\n\n"
                "    def test_slug_auto_generated(self):\n"
                "        article = Article.objects.create(\n"
                "            title='My Great Article',\n"
                "            content='content',\n"
                "            author=self.user,\n"
                "        )\n"
                "        self.assertEqual(article.slug, 'my-great-article')\n\n\n"
                "# === 2. Testing custom methods ===\n\n"
                "class ArticleMethodTests(TestCase):\n"
                "    @classmethod\n"
                "    def setUpTestData(cls):\n"
                "        cls.user = User.objects.create_user(\n"
                "            username='author', password='testpass123'\n"
                "        )\n"
                "        cls.article = Article.objects.create(\n"
                "            title='Test Article',\n"
                "            content='A short piece of content.',\n"
                "            author=cls.user,\n"
                "        )\n\n"
                "    def test_str_representation(self):\n"
                "        self.assertEqual(str(self.article), 'Test Article')\n\n"
                "    def test_get_absolute_url(self):\n"
                "        url = self.article.get_absolute_url()\n"
                "        self.assertEqual(url, f'/articles/{self.article.slug}/')\n\n"
                "    def test_reading_time(self):\n"
                "        # Assuming a reading_time property that calculates\n"
                "        # based on word count (200 words per minute)\n"
                "        self.assertGreaterEqual(self.article.reading_time, 1)\n\n"
                "    def test_is_published_default(self):\n"
                "        self.assertFalse(self.article.is_published)\n\n\n"
                "# === 3. Testing constraints ===\n\n"
                "class ArticleConstraintTests(TestCase):\n"
                "    @classmethod\n"
                "    def setUpTestData(cls):\n"
                "        cls.user = User.objects.create_user(\n"
                "            username='author', password='testpass123'\n"
                "        )\n\n"
                "    def test_unique_slug(self):\n"
                "        Article.objects.create(\n"
                "            title='First', slug='unique-slug',\n"
                "            content='content', author=self.user,\n"
                "        )\n"
                "        with self.assertRaises(IntegrityError):\n"
                "            Article.objects.create(\n"
                "                title='Second', slug='unique-slug',\n"
                "                content='content', author=self.user,\n"
                "            )\n\n\n"
                "# === 4. Testing signals ===\n\n"
                "class ArticleSignalTests(TestCase):\n"
                "    def test_profile_created_on_user_creation(self):\n"
                "        user = User.objects.create_user(\n"
                "            username='newuser', password='testpass123'\n"
                "        )\n"
                "        # Assuming a post_save signal creates a Profile\n"
                "        self.assertTrue(\n"
                "            Profile.objects.filter(user=user).exists()\n"
                "        )\n\n"
                "    def test_article_count_updated_on_save(self):\n"
                "        user = User.objects.create_user(\n"
                "            username='author', password='testpass123'\n"
                "        )\n"
                "        Article.objects.create(\n"
                "            title='Test', content='content', author=user\n"
                "        )\n"
                "        user.refresh_from_db()\n"
                "        self.assertEqual(user.profile.article_count, 1)"
            ),
        )

    # ------------------------------------------------------------------
    # 5. Testing Views (code_example)
    # ------------------------------------------------------------------

    def _testing_view_tests(self, module):
        return ModuleContent(
            module=module,
            title="Testing Views",
            content_type="code_example",
            order=5,
            content=(
                "View tests verify that your URLs resolve correctly, views "
                "return the right status codes, templates are rendered with "
                "the correct context, and permissions are enforced.\n\n"
                "\u2022 Status codes \u2014 200 for success, 302 for redirects, "
                "403 for forbidden, 404 for not found.\n"
                "\u2022 Templates \u2014 assertTemplateUsed checks that the right "
                "template was rendered.\n"
                "\u2022 Context \u2014 Inspect response.context to verify the data "
                "passed to the template.\n"
                "\u2022 Redirects \u2014 assertRedirects follows the redirect chain "
                "and verifies the final destination.\n"
                "\u2022 Permissions \u2014 Test that unauthenticated users are "
                "redirected and unauthorized users get 403."
            ),
            code_snippet=(
                "from django.test import TestCase\n"
                "from django.urls import reverse\n"
                "from django.contrib.auth.models import User\n\n\n"
                "# === 1. Testing status codes and templates ===\n\n"
                "class ArticleListViewTests(TestCase):\n"
                "    @classmethod\n"
                "    def setUpTestData(cls):\n"
                "        cls.user = User.objects.create_user(\n"
                "            username='testuser', password='testpass123'\n"
                "        )\n"
                "        # Create some test articles\n"
                "        for i in range(5):\n"
                "            Article.objects.create(\n"
                "                title=f'Article {i}',\n"
                "                content='content',\n"
                "                author=cls.user,\n"
                "                is_published=True,\n"
                "            )\n\n"
                "    def test_list_url_resolves(self):\n"
                "        url = reverse('article-list')\n"
                "        self.assertEqual(url, '/articles/')\n\n"
                "    def test_list_returns_200(self):\n"
                "        response = self.client.get(reverse('article-list'))\n"
                "        self.assertEqual(response.status_code, 200)\n\n"
                "    def test_list_uses_correct_template(self):\n"
                "        response = self.client.get(reverse('article-list'))\n"
                "        self.assertTemplateUsed(response, 'articles/list.html')\n\n"
                "    def test_list_context_contains_articles(self):\n"
                "        response = self.client.get(reverse('article-list'))\n"
                "        self.assertIn('articles', response.context)\n"
                "        self.assertEqual(len(response.context['articles']), 5)\n\n"
                "    def test_list_only_shows_published(self):\n"
                "        Article.objects.create(\n"
                "            title='Draft', content='content',\n"
                "            author=self.user, is_published=False,\n"
                "        )\n"
                "        response = self.client.get(reverse('article-list'))\n"
                "        self.assertEqual(len(response.context['articles']), 5)\n\n\n"
                "# === 2. Testing redirects and permissions ===\n\n"
                "class ArticleCreateViewTests(TestCase):\n"
                "    @classmethod\n"
                "    def setUpTestData(cls):\n"
                "        cls.user = User.objects.create_user(\n"
                "            username='testuser', password='testpass123'\n"
                "        )\n\n"
                "    def test_redirect_if_not_logged_in(self):\n"
                "        response = self.client.get(reverse('article-create'))\n"
                "        self.assertRedirects(\n"
                "            response,\n"
                "            f'/accounts/login/?next={reverse(\"article-create\")}',\n"
                "        )\n\n"
                "    def test_logged_in_user_can_access(self):\n"
                "        self.client.login(username='testuser', password='testpass123')\n"
                "        response = self.client.get(reverse('article-create'))\n"
                "        self.assertEqual(response.status_code, 200)\n\n"
                "    def test_post_creates_article(self):\n"
                "        self.client.login(username='testuser', password='testpass123')\n"
                "        response = self.client.post(reverse('article-create'), {\n"
                "            'title': 'New Article',\n"
                "            'content': 'Article content here.',\n"
                "        })\n"
                "        self.assertEqual(response.status_code, 302)\n"
                "        self.assertTrue(\n"
                "            Article.objects.filter(title='New Article').exists()\n"
                "        )\n\n"
                "    def test_invalid_post_shows_errors(self):\n"
                "        self.client.login(username='testuser', password='testpass123')\n"
                "        response = self.client.post(reverse('article-create'), {\n"
                "            'title': '',  # Required field\n"
                "            'content': 'content',\n"
                "        })\n"
                "        self.assertEqual(response.status_code, 200)  # Re-renders form\n"
                "        self.assertFormError(response, 'form', 'title', 'This field is required.')\n\n\n"
                "# === 3. Testing detail views and 404s ===\n\n"
                "class ArticleDetailViewTests(TestCase):\n"
                "    @classmethod\n"
                "    def setUpTestData(cls):\n"
                "        cls.user = User.objects.create_user(\n"
                "            username='testuser', password='testpass123'\n"
                "        )\n"
                "        cls.article = Article.objects.create(\n"
                "            title='Test Article', slug='test-article',\n"
                "            content='content', author=cls.user,\n"
                "            is_published=True,\n"
                "        )\n\n"
                "    def test_detail_returns_200(self):\n"
                "        response = self.client.get(\n"
                "            reverse('article-detail', args=[self.article.slug])\n"
                "        )\n"
                "        self.assertEqual(response.status_code, 200)\n\n"
                "    def test_detail_context(self):\n"
                "        response = self.client.get(\n"
                "            reverse('article-detail', args=[self.article.slug])\n"
                "        )\n"
                "        self.assertEqual(response.context['article'], self.article)\n\n"
                "    def test_nonexistent_slug_returns_404(self):\n"
                "        response = self.client.get(\n"
                "            reverse('article-detail', args=['no-such-article'])\n"
                "        )\n"
                "        self.assertEqual(response.status_code, 404)\n\n"
                "    def test_response_contains_title(self):\n"
                "        response = self.client.get(\n"
                "            reverse('article-detail', args=[self.article.slug])\n"
                "        )\n"
                "        self.assertContains(response, 'Test Article')"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Testing DRF APIs (code_example)
    # ------------------------------------------------------------------

    def _testing_api_tests(self, module):
        return ModuleContent(
            module=module,
            title="Testing REST APIs",
            content_type="code_example",
            order=6,
            content=(
                "Django REST Framework provides its own test utilities built "
                "on top of Django's test client. APIClient supports all HTTP "
                "methods and handles authentication, content negotiation, and "
                "JSON serialization.\n\n"
                "\u2022 APIClient \u2014 Extended test client with force_authenticate "
                "for easy auth in tests.\n"
                "\u2022 APITestCase \u2014 TestCase subclass that uses APIClient as "
                "self.client.\n"
                "\u2022 Serializer tests \u2014 Validate that serializers accept valid "
                "data and reject invalid data.\n"
                "\u2022 Authentication tests \u2014 Verify that endpoints require "
                "proper credentials."
            ),
            code_snippet=(
                "from django.test import TestCase\n"
                "from django.contrib.auth.models import User\n"
                "from rest_framework.test import APIClient, APITestCase\n"
                "from rest_framework import status\n\n\n"
                "# === 1. Using APIClient ===\n\n"
                "class ArticleAPITests(APITestCase):\n"
                "    @classmethod\n"
                "    def setUpTestData(cls):\n"
                "        cls.user = User.objects.create_user(\n"
                "            username='apiuser', password='testpass123'\n"
                "        )\n"
                "        cls.article = Article.objects.create(\n"
                "            title='API Article',\n"
                "            content='content',\n"
                "            author=cls.user,\n"
                "        )\n\n"
                "    def test_list_articles(self):\n"
                "        response = self.client.get('/api/articles/')\n"
                "        self.assertEqual(response.status_code, status.HTTP_200_OK)\n"
                "        self.assertEqual(len(response.data), 1)\n\n"
                "    def test_retrieve_article(self):\n"
                "        response = self.client.get(\n"
                "            f'/api/articles/{self.article.pk}/'\n"
                "        )\n"
                "        self.assertEqual(response.status_code, status.HTTP_200_OK)\n"
                "        self.assertEqual(response.data['title'], 'API Article')\n\n"
                "    def test_create_article_authenticated(self):\n"
                "        self.client.force_authenticate(user=self.user)\n"
                "        response = self.client.post('/api/articles/', {\n"
                "            'title': 'New Article',\n"
                "            'content': 'New content',\n"
                "        })\n"
                "        self.assertEqual(\n"
                "            response.status_code, status.HTTP_201_CREATED\n"
                "        )\n"
                "        self.assertEqual(Article.objects.count(), 2)\n\n"
                "    def test_create_article_unauthenticated(self):\n"
                "        response = self.client.post('/api/articles/', {\n"
                "            'title': 'New Article',\n"
                "            'content': 'content',\n"
                "        })\n"
                "        self.assertEqual(\n"
                "            response.status_code, status.HTTP_401_UNAUTHORIZED\n"
                "        )\n\n"
                "    def test_update_own_article(self):\n"
                "        self.client.force_authenticate(user=self.user)\n"
                "        response = self.client.patch(\n"
                "            f'/api/articles/{self.article.pk}/',\n"
                "            {'title': 'Updated Title'},\n"
                "        )\n"
                "        self.assertEqual(response.status_code, status.HTTP_200_OK)\n"
                "        self.article.refresh_from_db()\n"
                "        self.assertEqual(self.article.title, 'Updated Title')\n\n"
                "    def test_delete_article(self):\n"
                "        self.client.force_authenticate(user=self.user)\n"
                "        response = self.client.delete(\n"
                "            f'/api/articles/{self.article.pk}/'\n"
                "        )\n"
                "        self.assertEqual(\n"
                "            response.status_code, status.HTTP_204_NO_CONTENT\n"
                "        )\n"
                "        self.assertEqual(Article.objects.count(), 0)\n\n\n"
                "# === 2. Testing serializer validation ===\n\n"
                "class ArticleSerializerTests(TestCase):\n"
                "    def test_valid_data(self):\n"
                "        data = {\n"
                "            'title': 'Valid Article',\n"
                "            'content': 'Some content here.',\n"
                "        }\n"
                "        serializer = ArticleSerializer(data=data)\n"
                "        self.assertTrue(serializer.is_valid())\n\n"
                "    def test_missing_title(self):\n"
                "        data = {'content': 'content'}\n"
                "        serializer = ArticleSerializer(data=data)\n"
                "        self.assertFalse(serializer.is_valid())\n"
                "        self.assertIn('title', serializer.errors)\n\n"
                "    def test_title_too_long(self):\n"
                "        data = {\n"
                "            'title': 'x' * 201,\n"
                "            'content': 'content',\n"
                "        }\n"
                "        serializer = ArticleSerializer(data=data)\n"
                "        self.assertFalse(serializer.is_valid())\n\n\n"
                "# === 3. Testing with token authentication ===\n\n"
                "class TokenAuthAPITests(APITestCase):\n"
                "    def setUp(self):\n"
                "        self.user = User.objects.create_user(\n"
                "            username='tokenuser', password='testpass123'\n"
                "        )\n"
                "        # Assuming Token auth is configured\n"
                "        # from rest_framework.authtoken.models import Token\n"
                "        # self.token = Token.objects.create(user=self.user)\n"
                "        # self.client.credentials(\n"
                "        #     HTTP_AUTHORIZATION=f'Token {self.token.key}'\n"
                "        # )\n\n"
                "    def test_authenticated_request(self):\n"
                "        self.client.force_authenticate(user=self.user)\n"
                "        response = self.client.get('/api/articles/')\n"
                "        self.assertEqual(response.status_code, status.HTTP_200_OK)"
            ),
        )

    # ------------------------------------------------------------------
    # 7. Mocking and Patching (code_example)
    # ------------------------------------------------------------------

    def _testing_mocking(self, module):
        return ModuleContent(
            module=module,
            title="Mocking and Patching",
            content_type="code_example",
            order=7,
            content=(
                "Mocking lets you replace parts of your system with fake "
                "objects during tests. This is essential for isolating the "
                "code under test from external dependencies like APIs, email "
                "services, and payment gateways.\n\n"
                "\u2022 unittest.mock.patch \u2014 Temporarily replaces an object with "
                "a mock. Use as a decorator or context manager.\n"
                "\u2022 MagicMock \u2014 A flexible mock that auto-creates attributes "
                "and records how it was called.\n"
                "\u2022 side_effect \u2014 Makes a mock raise an exception or return "
                "different values on successive calls.\n"
                "\u2022 patch.object \u2014 Patches a specific attribute on an object "
                "rather than a module-level name."
            ),
            code_snippet=(
                "from unittest.mock import patch, MagicMock, PropertyMock\n"
                "from django.test import TestCase\n"
                "from django.core import mail\n\n\n"
                "# === 1. Patching external API calls ===\n\n"
                "class WeatherServiceTests(TestCase):\n"
                "    @patch('myapp.services.requests.get')\n"
                "    def test_get_weather_success(self, mock_get):\n"
                "        # Configure the mock to return a fake response\n"
                "        mock_response = MagicMock()\n"
                "        mock_response.status_code = 200\n"
                "        mock_response.json.return_value = {\n"
                "            'temperature': 72,\n"
                "            'condition': 'sunny',\n"
                "        }\n"
                "        mock_get.return_value = mock_response\n\n"
                "        # Call the function under test\n"
                "        result = get_weather('New York')\n\n"
                "        # Verify the result\n"
                "        self.assertEqual(result['temperature'], 72)\n"
                "        mock_get.assert_called_once_with(\n"
                "            'https://api.weather.com/v1/current',\n"
                "            params={'city': 'New York'},\n"
                "        )\n\n"
                "    @patch('myapp.services.requests.get')\n"
                "    def test_get_weather_api_error(self, mock_get):\n"
                "        # Simulate an API failure\n"
                "        mock_get.side_effect = ConnectionError('API down')\n\n"
                "        result = get_weather('New York')\n"
                "        self.assertIsNone(result)\n\n\n"
                "# === 2. Mocking email sending ===\n\n"
                "class NotificationTests(TestCase):\n"
                "    def test_welcome_email_sent(self):\n"
                "        # Django's test runner uses a special email backend\n"
                "        # that captures emails in mail.outbox\n"
                "        send_welcome_email('user@example.com')\n\n"
                "        self.assertEqual(len(mail.outbox), 1)\n"
                "        self.assertEqual(mail.outbox[0].subject, 'Welcome!')\n"
                "        self.assertIn('user@example.com', mail.outbox[0].to)\n\n"
                "    @patch('myapp.notifications.send_mail')\n"
                "    def test_notification_on_order(self, mock_send):\n"
                "        process_order(order_id=42)\n\n"
                "        mock_send.assert_called_once()\n"
                "        call_args = mock_send.call_args\n"
                "        self.assertIn('Order #42', call_args[1]['subject'])\n\n\n"
                "# === 3. Using side_effect for multiple calls ===\n\n"
                "class RetryTests(TestCase):\n"
                "    @patch('myapp.services.requests.get')\n"
                "    def test_retry_on_failure(self, mock_get):\n"
                "        # First call fails, second succeeds\n"
                "        mock_get.side_effect = [\n"
                "            ConnectionError('timeout'),\n"
                "            MagicMock(status_code=200, json=lambda: {'ok': True}),\n"
                "        ]\n\n"
                "        result = fetch_with_retry('https://api.example.com/data')\n\n"
                "        self.assertTrue(result['ok'])\n"
                "        self.assertEqual(mock_get.call_count, 2)\n\n\n"
                "# === 4. Patching datetime for time-dependent tests ===\n\n"
                "class TimeDependentTests(TestCase):\n"
                "    @patch('myapp.models.timezone.now')\n"
                "    def test_article_is_recent(self, mock_now):\n"
                "        from django.utils import timezone\n"
                "        from datetime import timedelta\n\n"
                "        fake_now = timezone.datetime(2024, 6, 15, tzinfo=timezone.utc)\n"
                "        mock_now.return_value = fake_now\n\n"
                "        article = Article(\n"
                "            created_at=fake_now - timedelta(hours=1)\n"
                "        )\n"
                "        self.assertTrue(article.is_recent())  # Within 24 hours\n\n"
                "    @patch('myapp.models.timezone.now')\n"
                "    def test_article_is_not_recent(self, mock_now):\n"
                "        from django.utils import timezone\n"
                "        from datetime import timedelta\n\n"
                "        fake_now = timezone.datetime(2024, 6, 15, tzinfo=timezone.utc)\n"
                "        mock_now.return_value = fake_now\n\n"
                "        article = Article(\n"
                "            created_at=fake_now - timedelta(days=7)\n"
                "        )\n"
                "        self.assertFalse(article.is_recent())\n\n\n"
                "# === 5. Patching at the class level ===\n\n"
                "@patch('myapp.services.PaymentGateway')\n"
                "class PaymentTests(TestCase):\n"
                "    def test_successful_payment(self, MockGateway):\n"
                "        mock_instance = MockGateway.return_value\n"
                "        mock_instance.charge.return_value = {\n"
                "            'status': 'success', 'transaction_id': 'tx_123'\n"
                "        }\n\n"
                "        result = process_payment(amount=99.99, card='tok_visa')\n\n"
                "        self.assertEqual(result['status'], 'success')\n"
                "        mock_instance.charge.assert_called_once_with(\n"
                "            amount=99.99, token='tok_visa'\n"
                "        )\n\n"
                "    def test_payment_declined(self, MockGateway):\n"
                "        mock_instance = MockGateway.return_value\n"
                "        mock_instance.charge.side_effect = PaymentDeclinedError(\n"
                "            'Insufficient funds'\n"
                "        )\n\n"
                "        with self.assertRaises(PaymentDeclinedError):\n"
                "            process_payment(amount=99.99, card='tok_visa')"
            ),
        )

    # ------------------------------------------------------------------
    # 8. Coverage Analysis Demo (demo)
    # ------------------------------------------------------------------

    def _testing_coverage_demo(self, module):
        return ModuleContent(
            module=module,
            title="Coverage Analysis Demo",
            content_type="demo",
            order=8,
            content=(
                "Code coverage measures which lines of your code are executed "
                "during tests. This demo simulates a coverage analysis tool in "
                "pure Python \u2014 it tracks which lines run, calculates coverage "
                "percentages, and highlights uncovered lines, just like the "
                "real 'coverage.py' tool."
            ),
            code_snippet=(
                "# Coverage Analysis Demo\n"
                "# Simulates coverage tracking in pure Python\n\n"
                "import time\n\n\n"
                "class CoverageTracker:\n"
                "    \"\"\"Tracks which lines of code are executed.\"\"\"\n\n"
                "    def __init__(self):\n"
                "        self.modules = {}\n\n"
                "    def register(self, module_name, total_lines, executable_lines):\n"
                "        self.modules[module_name] = {\n"
                "            'total': total_lines,\n"
                "            'executable': set(executable_lines),\n"
                "            'executed': set(),\n"
                "        }\n\n"
                "    def mark_executed(self, module_name, line_numbers):\n"
                "        if module_name in self.modules:\n"
                "            self.modules[module_name]['executed'].update(line_numbers)\n\n"
                "    def get_coverage(self, module_name):\n"
                "        mod = self.modules[module_name]\n"
                "        executable = mod['executable']\n"
                "        executed = mod['executed'] & executable\n"
                "        pct = (len(executed) / len(executable) * 100) if executable else 0\n"
                "        missing = sorted(executable - executed)\n"
                "        return {\n"
                "            'statements': len(executable),\n"
                "            'executed': len(executed),\n"
                "            'missing': missing,\n"
                "            'coverage': pct,\n"
                "        }\n\n"
                "    def report(self):\n"
                "        print(f'{\"Module\":<30s} {\"Stmts\":>6s} {\"Miss\":>6s} '\n"
                "              f'{\"Cover\":>7s}   Missing')\n"
                "        print('-' * 75)\n\n"
                "        total_stmts = 0\n"
                "        total_exec = 0\n\n"
                "        for name in sorted(self.modules):\n"
                "            cov = self.get_coverage(name)\n"
                "            total_stmts += cov['statements']\n"
                "            total_exec += cov['executed']\n"
                "            miss = len(cov['missing'])\n"
                "            missing_str = self._format_ranges(cov['missing'])\n"
                "            bar = self._bar(cov['coverage'])\n"
                "            print(\n"
                "                f'{name:<30s} {cov[\"statements\"]:>6d} '\n"
                "                f'{miss:>6d} {cov[\"coverage\"]:>6.0f}%   '\n"
                "                f'{bar}  {missing_str}'\n"
                "            )\n\n"
                "        print('-' * 75)\n"
                "        total_pct = (total_exec / total_stmts * 100) if total_stmts else 0\n"
                "        total_miss = total_stmts - total_exec\n"
                "        bar = self._bar(total_pct)\n"
                "        print(\n"
                "            f'{\"TOTAL\":<30s} {total_stmts:>6d} '\n"
                "            f'{total_miss:>6d} {total_pct:>6.0f}%   {bar}'\n"
                "        )\n\n"
                "    def _bar(self, pct):\n"
                "        filled = int(pct / 5)\n"
                "        return '\\u2588' * filled + '\\u2591' * (20 - filled)\n\n"
                "    def _format_ranges(self, lines):\n"
                "        if not lines:\n"
                "            return ''\n"
                "        ranges = []\n"
                "        start = prev = lines[0]\n"
                "        for line in lines[1:]:\n"
                "            if line == prev + 1:\n"
                "                prev = line\n"
                "            else:\n"
                "                ranges.append(\n"
                "                    f'{start}-{prev}' if start != prev else str(start)\n"
                "                )\n"
                "                start = prev = line\n"
                "        ranges.append(\n"
                "            f'{start}-{prev}' if start != prev else str(start)\n"
                "        )\n"
                "        return ', '.join(ranges)\n\n\n"
                "# === Register modules with their line counts ===\n\n"
                "tracker = CoverageTracker()\n\n"
                "tracker.register('models.py', 85, list(range(1, 76)))\n"
                "tracker.register('views.py', 120, list(range(1, 101)))\n"
                "tracker.register('forms.py', 45, list(range(1, 40)))\n"
                "tracker.register('serializers.py', 60, list(range(1, 50)))\n"
                "tracker.register('utils.py', 35, list(range(1, 30)))\n"
                "tracker.register('signals.py', 25, list(range(1, 22)))\n\n\n"
                "# === Simulate running tests and tracking coverage ===\n\n"
                "print('=' * 75)\n"
                "print('  RUNNING TESTS WITH COVERAGE')\n"
                "print('=' * 75)\n"
                "print()\n\n"
                "# Simulate test_models.py running\n"
                "print('  Running test_models.py ...')\n"
                "tracker.mark_executed('models.py', list(range(1, 70)))\n"
                "tracker.mark_executed('signals.py', list(range(1, 18)))\n"
                "print('    4 tests passed')\n\n"
                "# Simulate test_views.py running\n"
                "print('  Running test_views.py ...')\n"
                "tracker.mark_executed('views.py', list(range(1, 82)))\n"
                "tracker.mark_executed('forms.py', list(range(1, 35)))\n"
                "tracker.mark_executed('models.py', list(range(1, 73)))\n"
                "print('    6 tests passed')\n\n"
                "# Simulate test_api.py running\n"
                "print('  Running test_api.py ...')\n"
                "tracker.mark_executed('serializers.py', list(range(1, 42)))\n"
                "tracker.mark_executed('views.py', list(range(1, 90)))\n"
                "print('    5 tests passed')\n\n"
                "# Simulate test_utils.py running\n"
                "print('  Running test_utils.py ...')\n"
                "tracker.mark_executed('utils.py', list(range(1, 28)))\n"
                "print('    3 tests passed')\n\n"
                "print(f'\\n  Total: 18 tests passed in 0.847s')\n\n\n"
                "# === Display coverage report ===\n\n"
                "print()\n"
                "print('=' * 75)\n"
                "print('  COVERAGE REPORT')\n"
                "print('=' * 75)\n"
                "print()\n"
                "tracker.report()\n\n\n"
                "# === Show tips ===\n\n"
                "print()\n"
                "print('=' * 75)\n"
                "print('  COVERAGE TIPS')\n"
                "print('=' * 75)\n"
                "print()\n"
                "print('  Running coverage in your project:')\n"
                "print('    pip install coverage')\n"
                "print('    coverage run manage.py test')\n"
                "print('    coverage report          # Terminal report')\n"
                "print('    coverage html            # HTML report in htmlcov/')\n"
                "print()\n"
                "print('  .coveragerc configuration:')\n"
                "print('    [run]')\n"
                "print('    source = .')\n"
                "print('    omit = */migrations/*, */tests/*, manage.py')\n"
                "print('    [report]')\n"
                "print('    fail_under = 80')\n"
                "print('    show_missing = True')\n"
                "print()\n"
                "print('  Aim for 80%+ coverage on business logic.')\n"
                "print('  100% coverage does not mean bug-free code!')\n"
                "print('  Focus on testing behavior, not just lines.')"
            ),
        )

    # ==================================================================
    # Security Best Practices module (7.4)
    # ==================================================================

    def _seed_security_module(self):
        self.stdout.write("Seeding Security Best Practices module...")

        category, created = Category.objects.get_or_create(
            slug="security",
            defaults={
                "name": "Security",
                "icon": "shield-exclamation",
                "description": (
                    "Learn how Django protects your application against common "
                    "web vulnerabilities and how to follow security best practices."
                ),
                "order": 12,
            },
        )
        self.stdout.write(
            f"  Category 'Security': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="security-best-practices",
            defaults={
                "title": "Security Best Practices",
                "description": (
                    "Understand Django's built-in security features and learn "
                    "how to protect your applications against CSRF, XSS, SQL "
                    "injection, clickjacking, and more. Includes a comprehensive "
                    "deployment security checklist."
                ),
                "category": category,
                "difficulty": "advanced",
                "order": 4,
                "estimated_time": 45,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Security Best Practices': "
            f"{'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="middleware").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Middleware")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_security_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_security_sections(self, module):
        return [
            self._security_overview(module),
            self._security_sql_injection(module),
            self._security_csrf_demo(module),
            self._security_csrf_configuration(module),
            self._security_xss_demo(module),
            self._security_https_config(module),
            self._security_clickjacking(module),
            self._security_checklist(module),
        ]

    # ------------------------------------------------------------------
    # 1. Security Overview (explanation)
    # ------------------------------------------------------------------

    def _security_overview(self, module):
        return ModuleContent(
            module=module,
            title="Django's Security Philosophy",
            content_type="explanation",
            order=1,
            content=(
                "Django was designed with security in mind from the start. The "
                "framework provides built-in protection against many of the most "
                "common web vulnerabilities listed in the OWASP Top 10.\n\n"
                "Built-in protections include:\n\n"
                "Cross-Site Request Forgery (CSRF) \u2014 Django's CSRF middleware "
                "requires a secret token in every POST request, preventing "
                "malicious sites from submitting forms on behalf of your users.\n\n"
                "Cross-Site Scripting (XSS) \u2014 Django's template engine "
                "auto-escapes all variables by default, so user-supplied data "
                "is rendered as text, not executable HTML or JavaScript.\n\n"
                "SQL Injection \u2014 Django's ORM uses parameterized queries "
                "everywhere. User input is never interpolated directly into SQL "
                "strings, even when you use filter(), exclude(), or Q objects.\n\n"
                "Clickjacking \u2014 The X-Frame-Options middleware prevents your "
                "site from being embedded in an iframe on another domain.\n\n"
                "HTTPS and Secure Cookies \u2014 Django provides settings to enforce "
                "HTTPS redirects, HTTP Strict Transport Security (HSTS), and "
                "secure cookie flags.\n\n"
                "Host Header Validation \u2014 ALLOWED_HOSTS prevents HTTP Host "
                "header attacks by whitelisting valid hostnames.\n\n"
                "OWASP Top 10 coverage:\n"
                "1. Injection \u2014 ORM parameterized queries\n"
                "2. Broken Authentication \u2014 django.contrib.auth with password "
                "hashing (PBKDF2, Argon2, bcrypt)\n"
                "3. Sensitive Data Exposure \u2014 HTTPS settings, secure cookies\n"
                "4. XML External Entities \u2014 Django does not parse XML by default\n"
                "5. Broken Access Control \u2014 permission decorators, LoginRequiredMixin\n"
                "6. Security Misconfiguration \u2014 deployment checklist (manage.py check --deploy)\n"
                "7. XSS \u2014 auto-escaping in templates\n"
                "8. Insecure Deserialization \u2014 signed cookies, session backends\n"
                "9. Using Components with Known Vulnerabilities \u2014 pip audit, Dependabot\n"
                "10. Insufficient Logging \u2014 Django's logging framework\n\n"
                "The key principle: Django is secure by default. You have to "
                "explicitly opt out of protections (e.g., mark_safe, |safe, "
                "@csrf_exempt). This means most developers get strong security "
                "without extra effort."
            ),
        )

    # ------------------------------------------------------------------
    # 2. SQL Injection Prevention (code_example)
    # ------------------------------------------------------------------

    def _security_sql_injection(self, module):
        return ModuleContent(
            module=module,
            title="SQL Injection Prevention",
            content_type="code_example",
            order=2,
            content=(
                "SQL injection is one of the most dangerous web vulnerabilities. "
                "An attacker injects malicious SQL into a query, potentially "
                "reading, modifying, or deleting your entire database.\n\n"
                "Django's ORM prevents SQL injection by using parameterized "
                "queries. When you write Article.objects.filter(title=user_input), "
                "Django sends the query and the parameter separately to the "
                "database driver. The database treats the parameter as data, "
                "never as executable SQL.\n\n"
                "Even when you need raw SQL, Django provides safe ways to do it:\n"
                "\u2022 Model.objects.raw() with parameters\n"
                "\u2022 connection.cursor() with parameterized execute()\n\n"
                "The DANGEROUS pattern is string formatting or concatenation "
                "with user input. Never do this."
            ),
            code_snippet=(
                "from django.db import connection\n\n\n"
                "# === SAFE: Django ORM (always parameterized) ===\n\n"
                "# filter() is safe — user_input is a parameter, not SQL\n"
                "results = Article.objects.filter(title=user_input)\n\n"
                "# Q objects are safe\n"
                "from django.db.models import Q\n"
                "results = Article.objects.filter(\n"
                "    Q(title__icontains=user_input) | Q(body__icontains=user_input)\n"
                ")\n\n"
                "# exclude(), get(), values(), annotate() — all safe\n"
                "results = Article.objects.exclude(author__username=user_input)\n\n\n"
                "# === SAFE: Raw queries with parameters ===\n\n"
                "# Positional parameters (%s)\n"
                "results = Article.objects.raw(\n"
                "    'SELECT * FROM articles WHERE title = %s',\n"
                "    [user_input],  # passed as parameter, NOT interpolated\n"
                ")\n\n"
                "# Using cursor with parameters\n"
                "with connection.cursor() as cursor:\n"
                "    cursor.execute(\n"
                "        'SELECT id, title FROM articles WHERE author_id = %s',\n"
                "        [user_id],  # safe — parameterized\n"
                "    )\n"
                "    rows = cursor.fetchall()\n\n\n"
                "# === DANGEROUS: String formatting (NEVER do this!) ===\n\n"
                "# BAD — vulnerable to SQL injection!\n"
                "# query = f\"SELECT * FROM articles WHERE title = '{user_input}'\"\n"
                "# cursor.execute(query)\n"
                "#\n"
                "# If user_input = \"'; DROP TABLE articles; --\"\n"
                "# The query becomes:\n"
                "# SELECT * FROM articles WHERE title = ''; DROP TABLE articles; --'\n"
                "#\n"
                "# BAD — % formatting is equally dangerous\n"
                "# query = \"SELECT * FROM articles WHERE title = '%s'\" % user_input\n\n\n"
                "# === SAFE: extra() with params (when you must use it) ===\n\n"
                "results = Article.objects.extra(\n"
                "    where=['title LIKE %s'],\n"
                "    params=['%' + search_term + '%'],  # parameterized\n"
                ")"
            ),
        )

    # ------------------------------------------------------------------
    # 3. CSRF Protection Demo (demo)
    # ------------------------------------------------------------------

    def _security_csrf_demo(self, module):
        return ModuleContent(
            module=module,
            title="CSRF Protection Demo",
            content_type="demo",
            order=3,
            content=(
                "Cross-Site Request Forgery (CSRF) tricks a user's browser into "
                "submitting a request to your site while the user is "
                "authenticated. This demo simulates how CSRF attacks work and "
                "how Django's token-based protection stops them."
            ),
            code_snippet=(
                "# CSRF Protection Demo\n"
                "# Simulates CSRF attacks and Django's token-based defense\n\n"
                "import hashlib\n"
                "import secrets\n\n\n"
                "class CSRFMiddleware:\n"
                "    \"\"\"Simulates Django's CSRF middleware.\"\"\"\n\n"
                "    def __init__(self):\n"
                "        self.valid_tokens = {}\n\n"
                "    def generate_token(self, session_id):\n"
                "        \"\"\"Generate a CSRF token tied to a session.\"\"\"\n"
                "        secret = secrets.token_hex(32)\n"
                "        token = hashlib.sha256(\n"
                "            f'{session_id}:{secret}'.encode()\n"
                "        ).hexdigest()\n"
                "        self.valid_tokens[session_id] = token\n"
                "        return token\n\n"
                "    def validate_token(self, session_id, token):\n"
                "        \"\"\"Check if the submitted token matches.\"\"\"\n"
                "        expected = self.valid_tokens.get(session_id)\n"
                "        if expected is None:\n"
                "            return False, 'No token issued for this session'\n"
                "        if token != expected:\n"
                "            return False, 'Token mismatch — possible CSRF attack'\n"
                "        return True, 'Token valid'\n\n\n"
                "class FakeSession:\n"
                "    \"\"\"Simulates a user session.\"\"\"\n"
                "    def __init__(self, user, session_id):\n"
                "        self.user = user\n"
                "        self.session_id = session_id\n"
                "        self.authenticated = True\n\n\n"
                "class FakeServer:\n"
                "    \"\"\"Simulates a Django server handling form submissions.\"\"\"\n\n"
                "    def __init__(self):\n"
                "        self.csrf = CSRFMiddleware()\n"
                "        self.balance = {'alice': 1000}\n\n"
                "    def render_transfer_form(self, session):\n"
                "        \"\"\"Render a form with a CSRF token (like {% csrf_token %}).\"\"\"\n"
                "        token = self.csrf.generate_token(session.session_id)\n"
                "        print(f'  Server renders form with hidden CSRF token')\n"
                "        print(f'  <input type=\"hidden\" name=\"csrfmiddlewaretoken\"')\n"
                "        print(f'         value=\"{token[:16]}...\">')\n"
                "        return token\n\n"
                "    def handle_transfer(self, session, amount, to_user, csrf_token):\n"
                "        \"\"\"Process a money transfer (POST request).\"\"\"\n"
                "        print(f'  Server receives POST: transfer ${amount} to {to_user}')\n\n"
                "        # Step 1: Check CSRF token\n"
                "        valid, message = self.csrf.validate_token(\n"
                "            session.session_id, csrf_token\n"
                "        )\n"
                "        if not valid:\n"
                "            print(f'  CSRF check FAILED: {message}')\n"
                "            print(f'  Response: 403 Forbidden')\n"
                "            return False\n\n"
                "        # Step 2: Process transfer\n"
                "        self.balance['alice'] -= amount\n"
                "        print(f'  CSRF check PASSED')\n"
                "        print(f'  Transfer complete. New balance: ${self.balance[\"alice\"]}')\n"
                "        return True\n\n\n"
                "# === Simulation ===\n\n"
                "server = FakeServer()\n"
                "alice_session = FakeSession('alice', 'sess_abc123')\n\n"
                "# --- Scenario 1: Legitimate form submission ---\n"
                "print('=== Scenario 1: Legitimate Request ===')\n"
                "print('Alice visits the transfer page on your site.')\n"
                "token = server.render_transfer_form(alice_session)\n"
                "print()\n"
                "print('Alice submits the form (browser sends the token):')\n"
                "server.handle_transfer(alice_session, 50, 'bob', token)\n\n"
                "# --- Scenario 2: CSRF attack (no token) ---\n"
                "print()\n"
                "print('=== Scenario 2: CSRF Attack (no token) ===')\n"
                "print('Attacker\\'s site has a hidden form that auto-submits:')\n"
                "print('  <form action=\"https://yoursite.com/transfer\" method=\"POST\">')\n"
                "print('    <input name=\"amount\" value=\"500\">')\n"
                "print('    <input name=\"to\" value=\"attacker\">')\n"
                "print('  </form>')\n"
                "print()\n"
                "print('Alice visits attacker\\'s site while logged in:')\n"
                "server.handle_transfer(alice_session, 500, 'attacker', '')\n\n"
                "# --- Scenario 3: CSRF attack (forged token) ---\n"
                "print()\n"
                "print('=== Scenario 3: CSRF Attack (forged token) ===')\n"
                "print('Attacker tries to guess the CSRF token:')\n"
                "server.handle_transfer(alice_session, 500, 'attacker', 'fake_token_123')\n\n"
                "print()\n"
                "print('=== Summary ===')\n"
                "print('Without a valid CSRF token, Django rejects the request.')\n"
                "print('The token is unique per session and cannot be guessed.')\n"
                "print(f'Alice\\'s final balance: ${server.balance[\"alice\"]}')"
            ),
        )

    # ------------------------------------------------------------------
    # 4. CSRF Configuration (code_example)
    # ------------------------------------------------------------------

    def _security_csrf_configuration(self, module):
        return ModuleContent(
            module=module,
            title="CSRF Configuration",
            content_type="code_example",
            order=4,
            content=(
                "Django's CSRF protection is enabled by default via the "
                "CsrfViewMiddleware. Here is how to configure it for different "
                "scenarios: standard forms, AJAX requests, and API endpoints.\n\n"
                "Key settings:\n"
                "\u2022 CSRF_COOKIE_SECURE \u2014 Only send the CSRF cookie over HTTPS.\n"
                "\u2022 CSRF_COOKIE_HTTPONLY \u2014 Prevent JavaScript from reading the "
                "cookie (use the hidden input instead).\n"
                "\u2022 CSRF_TRUSTED_ORIGINS \u2014 Whitelist origins for cross-origin "
                "POST requests.\n"
                "\u2022 CSRF_USE_SESSIONS \u2014 Store the CSRF token in the session "
                "instead of a cookie (more secure but requires sessions)."
            ),
            code_snippet=(
                "# === settings.py — CSRF configuration ===\n\n"
                "MIDDLEWARE = [\n"
                "    'django.middleware.security.SecurityMiddleware',\n"
                "    'django.contrib.sessions.middleware.SessionMiddleware',\n"
                "    'django.middleware.common.CommonMiddleware',\n"
                "    'django.middleware.csrf.CsrfViewMiddleware',  # CSRF protection\n"
                "    'django.contrib.auth.middleware.AuthenticationMiddleware',\n"
                "    'django.middleware.clickjacking.XFrameOptionsMiddleware',\n"
                "]\n\n"
                "# Production CSRF settings\n"
                "CSRF_COOKIE_SECURE = True       # HTTPS only\n"
                "CSRF_COOKIE_HTTPONLY = False     # JS needs to read it for AJAX\n"
                "CSRF_TRUSTED_ORIGINS = [\n"
                "    'https://yourdomain.com',\n"
                "    'https://www.yourdomain.com',\n"
                "]\n\n\n"
                "# === Template: Using {% csrf_token %} in forms ===\n\n"
                "# <form method=\"post\" action=\"/transfer/\">\n"
                "#     {% csrf_token %}\n"
                "#     <input name=\"amount\" type=\"number\">\n"
                "#     <button type=\"submit\">Transfer</button>\n"
                "# </form>\n"
                "#\n"
                "# This renders a hidden input:\n"
                "# <input type=\"hidden\" name=\"csrfmiddlewaretoken\"\n"
                "#        value=\"abc123...\">\n\n\n"
                "# === AJAX: Sending CSRF token with fetch/axios ===\n\n"
                "# JavaScript — read token from cookie\n"
                "# function getCookie(name) {\n"
                "#     const value = `; ${document.cookie}`;\n"
                "#     const parts = value.split(`; ${name}=`);\n"
                "#     if (parts.length === 2) return parts.pop().split(';').shift();\n"
                "# }\n"
                "#\n"
                "# fetch('/api/transfer/', {\n"
                "#     method: 'POST',\n"
                "#     headers: {\n"
                "#         'Content-Type': 'application/json',\n"
                "#         'X-CSRFToken': getCookie('csrftoken'),\n"
                "#     },\n"
                "#     body: JSON.stringify({ amount: 50, to: 'bob' }),\n"
                "# });\n\n\n"
                "# === Exempting views from CSRF (use sparingly!) ===\n\n"
                "from django.views.decorators.csrf import csrf_exempt, csrf_protect\n\n\n"
                "# Exempt a single view (e.g., a webhook endpoint)\n"
                "@csrf_exempt\n"
                "def stripe_webhook(request):\n"
                "    # Verify using Stripe's signature instead\n"
                "    payload = request.body\n"
                "    sig = request.META.get('HTTP_STRIPE_SIGNATURE')\n"
                "    # ... verify signature ...\n"
                "    return JsonResponse({'status': 'ok'})\n\n\n"
                "# Re-enable CSRF on a specific view in an exempt URL group\n"
                "@csrf_protect\n"
                "def sensitive_action(request):\n"
                "    # This view requires CSRF even if the urlconf is exempt\n"
                "    pass"
            ),
        )

    # ------------------------------------------------------------------
    # 5. XSS Prevention Demo (demo)
    # ------------------------------------------------------------------

    def _security_xss_demo(self, module):
        return ModuleContent(
            module=module,
            title="XSS Prevention Demo",
            content_type="demo",
            order=5,
            content=(
                "Cross-Site Scripting (XSS) injects malicious JavaScript into "
                "pages viewed by other users. Django's template engine prevents "
                "this by auto-escaping all variables. This demo shows what "
                "auto-escaping does, what happens when you bypass it with the "
                "|safe filter, and how to sanitize HTML safely."
            ),
            code_snippet=(
                "# XSS Prevention Demo\n"
                "# Shows how Django's auto-escaping protects against XSS\n\n"
                "import html as html_module\n\n\n"
                "def django_auto_escape(value):\n"
                "    \"\"\"Simulates Django's template auto-escaping.\n\n"
                "    Django replaces these characters in every {{ variable }}:\n"
                "      < -> &lt;    > -> &gt;    & -> &amp;\n"
                "      ' -> &#x27;  \" -> &quot;\n"
                "    \"\"\"\n"
                "    return html_module.escape(str(value))\n\n\n"
                "def render_with_safe_filter(value):\n"
                "    \"\"\"Simulates {{ variable|safe }} — NO escaping.\"\"\"\n"
                "    return str(value)\n\n\n"
                "ALLOWED_TAGS = {'b', 'i', 'em', 'strong', 'a', 'p', 'br', 'ul', 'li'}\n\n\n"
                "def sanitize_html(value):\n"
                "    \"\"\"Basic HTML sanitizer — keeps only allowed tags.\"\"\"\n"
                "    import re\n"
                "    def replace_tag(match):\n"
                "        tag = match.group(1).strip('/').split()[0].lower()\n"
                "        if tag in ALLOWED_TAGS:\n"
                "            return match.group(0)\n"
                "        return django_auto_escape(match.group(0))\n"
                "    return re.sub(r'<([^>]+)>', replace_tag, value)\n\n\n"
                "# === Test cases ===\n\n"
                "test_inputs = [\n"
                "    ('Normal text', 'Hello, World!'),\n"
                "    ('Script injection', '<script>alert(\"XSS\")</script>'),\n"
                "    ('Image onerror', '<img src=x onerror=alert(\"XSS\")>'),\n"
                "    ('Link with JS', '<a href=\"javascript:alert(1)\">Click me</a>'),\n"
                "    ('Bold text (safe HTML)', '<b>Important</b> announcement'),\n"
                "    ('Mixed content', '<b>Hello</b> <script>steal_cookies()</script>'),\n"
                "]\n\n"
                "print('=== Django Auto-Escaping (Default) ===')\n"
                "print('Every {{ variable }} in a template is escaped.\\n')\n"
                "for label, user_input in test_inputs:\n"
                "    escaped = django_auto_escape(user_input)\n"
                "    safe = escaped == user_input\n"
                "    status = 'UNCHANGED' if safe else 'ESCAPED'\n"
                "    print(f'  {label}:')\n"
                "    print(f'    Input:  {user_input}')\n"
                "    print(f'    Output: {escaped}  [{status}]')\n"
                "    print()\n\n"
                "print('=== Using |safe Filter (DANGEROUS) ===')\n"
                "print('{{ variable|safe }} disables escaping.\\n')\n"
                "for label, user_input in test_inputs:\n"
                "    raw = render_with_safe_filter(user_input)\n"
                "    print(f'  {label}:')\n"
                "    print(f'    Output: {raw}  [NO ESCAPING]')\n"
                "    if '<script>' in raw or 'onerror' in raw or 'javascript:' in raw:\n"
                "        print(f'    WARNING: This would execute malicious code!')\n"
                "    print()\n\n"
                "print('=== Sanitized HTML (Safe Subset) ===')\n"
                "print('Allow only safe tags like <b>, <i>, <a>.\\n')\n"
                "for label, user_input in test_inputs:\n"
                "    sanitized = sanitize_html(user_input)\n"
                "    print(f'  {label}:')\n"
                "    print(f'    Input:     {user_input}')\n"
                "    print(f'    Sanitized: {sanitized}')\n"
                "    print()\n\n"
                "print('=== Summary ===')\n"
                "print('1. Auto-escaping (default) stops ALL XSS in templates.')\n"
                "print('2. |safe and mark_safe() bypass escaping — use only with')\n"
                "print('   trusted content you generated yourself.')\n"
                "print('3. If you must allow user HTML, sanitize it with a library')\n"
                "print('   like bleach or nh3 before marking it safe.')"
            ),
        )

    # ------------------------------------------------------------------
    # 6. HTTPS and Secure Configuration (code_example)
    # ------------------------------------------------------------------

    def _security_https_config(self, module):
        return ModuleContent(
            module=module,
            title="HTTPS and Secure Configuration",
            content_type="code_example",
            order=6,
            content=(
                "HTTPS encrypts all traffic between the browser and your server, "
                "preventing eavesdropping and tampering. Django provides several "
                "settings to enforce HTTPS and harden your HTTP headers.\n\n"
                "Key concepts:\n"
                "\u2022 SECURE_SSL_REDIRECT \u2014 Redirects all HTTP requests to HTTPS.\n"
                "\u2022 HSTS (HTTP Strict Transport Security) \u2014 Tells browsers to "
                "always use HTTPS for your domain, even if the user types http://.\n"
                "\u2022 Secure cookies \u2014 Ensures session and CSRF cookies are only "
                "sent over HTTPS.\n"
                "\u2022 Content-Security-Policy \u2014 Controls which resources the "
                "browser is allowed to load."
            ),
            code_snippet=(
                "# === settings/production.py — Security settings ===\n\n"
                "# --- HTTPS ---\n"
                "SECURE_SSL_REDIRECT = True  # Redirect HTTP -> HTTPS\n"
                "SECURE_PROXY_SSL_HEADER = (\n"
                "    'HTTP_X_FORWARDED_PROTO', 'https'\n"
                ")  # Trust proxy's X-Forwarded-Proto header\n\n"
                "# --- HSTS (HTTP Strict Transport Security) ---\n"
                "SECURE_HSTS_SECONDS = 31536000       # 1 year\n"
                "SECURE_HSTS_INCLUDE_SUBDOMAINS = True # Apply to all subdomains\n"
                "SECURE_HSTS_PRELOAD = True            # Allow browser preload list\n\n"
                "# --- Secure Cookies ---\n"
                "SESSION_COOKIE_SECURE = True    # Session cookie HTTPS only\n"
                "CSRF_COOKIE_SECURE = True       # CSRF cookie HTTPS only\n"
                "SESSION_COOKIE_HTTPONLY = True   # No JS access to session cookie\n"
                "SESSION_COOKIE_AGE = 1209600    # 2 weeks in seconds\n\n"
                "# --- Content Security ---\n"
                "SECURE_CONTENT_TYPE_NOSNIFF = True  # X-Content-Type-Options: nosniff\n"
                "SECURE_BROWSER_XSS_FILTER = True    # X-XSS-Protection: 1; mode=block\n\n"
                "# --- X-Frame-Options (clickjacking) ---\n"
                "X_FRAME_OPTIONS = 'DENY'  # Prevent all framing\n\n\n"
                "# === Content-Security-Policy (via django-csp or middleware) ===\n\n"
                "# If using django-csp:\n"
                "# CSP_DEFAULT_SRC = (\"'self'\",)\n"
                "# CSP_SCRIPT_SRC = (\"'self'\", 'cdn.jsdelivr.net')\n"
                "# CSP_STYLE_SRC = (\"'self'\", \"'unsafe-inline'\", 'cdn.jsdelivr.net')\n"
                "# CSP_IMG_SRC = (\"'self'\", 'data:')\n"
                "# CSP_FONT_SRC = (\"'self'\", 'fonts.googleapis.com')\n\n"
                "# Or add CSP via SecurityMiddleware / custom middleware:\n"
                "# class CSPMiddleware:\n"
                "#     def __init__(self, get_response):\n"
                "#         self.get_response = get_response\n"
                "#\n"
                "#     def __call__(self, request):\n"
                "#         response = self.get_response(request)\n"
                "#         response['Content-Security-Policy'] = (\n"
                "#             \"default-src 'self'; \"\n"
                "#             \"script-src 'self' cdn.jsdelivr.net; \"\n"
                "#             \"style-src 'self' 'unsafe-inline';\"\n"
                "#         )\n"
                "#         return response\n\n\n"
                "# === Verify your settings with Django's check framework ===\n\n"
                "# Run this command before deploying:\n"
                "# python manage.py check --deploy\n"
                "#\n"
                "# It checks for:\n"
                "#   - DEBUG = True (should be False)\n"
                "#   - Missing HTTPS settings\n"
                "#   - Insecure cookie settings\n"
                "#   - Missing ALLOWED_HOSTS\n"
                "#   - And more..."
            ),
        )

    # ------------------------------------------------------------------
    # 7. Clickjacking Protection (code_example)
    # ------------------------------------------------------------------

    def _security_clickjacking(self, module):
        return ModuleContent(
            module=module,
            title="Clickjacking Protection",
            content_type="code_example",
            order=7,
            content=(
                "Clickjacking tricks users into clicking something different from "
                "what they perceive. An attacker loads your site in a transparent "
                "iframe and overlays it on a malicious page. The user thinks they "
                "are clicking the attacker's page, but they are actually clicking "
                "buttons on your site.\n\n"
                "Django protects against this with the XFrameOptionsMiddleware, "
                "which sets the X-Frame-Options header. Modern browsers also "
                "support the Content-Security-Policy frame-ancestors directive, "
                "which is more flexible."
            ),
            code_snippet=(
                "# === X-Frame-Options (Django built-in) ===\n\n"
                "# settings.py\n"
                "MIDDLEWARE = [\n"
                "    # ...\n"
                "    'django.middleware.clickjacking.XFrameOptionsMiddleware',\n"
                "]\n\n"
                "# Options:\n"
                "X_FRAME_OPTIONS = 'DENY'       # No framing at all (most secure)\n"
                "# X_FRAME_OPTIONS = 'SAMEORIGIN'  # Allow framing by same origin\n\n\n"
                "# === Per-view overrides ===\n\n"
                "from django.views.decorators.clickjacking import (\n"
                "    xframe_options_deny,\n"
                "    xframe_options_sameorigin,\n"
                "    xframe_options_exempt,\n"
                ")\n\n\n"
                "# Force DENY on a specific view\n"
                "@xframe_options_deny\n"
                "def sensitive_page(request):\n"
                "    return render(request, 'sensitive.html')\n\n\n"
                "# Allow same-origin framing (e.g., for an internal dashboard)\n"
                "@xframe_options_sameorigin\n"
                "def embeddable_widget(request):\n"
                "    return render(request, 'widget.html')\n\n\n"
                "# Exempt a view from X-Frame-Options (e.g., public embed)\n"
                "@xframe_options_exempt\n"
                "def public_embed(request):\n"
                "    return render(request, 'embed.html')\n\n\n"
                "# === CSP frame-ancestors (modern replacement) ===\n\n"
                "# Content-Security-Policy: frame-ancestors 'none';\n"
                "#   -> equivalent to X-Frame-Options: DENY\n"
                "#\n"
                "# Content-Security-Policy: frame-ancestors 'self';\n"
                "#   -> equivalent to X-Frame-Options: SAMEORIGIN\n"
                "#\n"
                "# Content-Security-Policy: frame-ancestors 'self' https://trusted.com;\n"
                "#   -> allow framing by self and trusted.com (not possible with X-Frame-Options)\n\n"
                "# Example middleware:\n"
                "# class FrameAncestorsMiddleware:\n"
                "#     def __init__(self, get_response):\n"
                "#         self.get_response = get_response\n"
                "#\n"
                "#     def __call__(self, request):\n"
                "#         response = self.get_response(request)\n"
                "#         response['Content-Security-Policy'] = (\n"
                "#             \"frame-ancestors 'self'\"\n"
                "#         )\n"
                "#         return response"
            ),
        )

    # ------------------------------------------------------------------
    # 8. Security Checklist (explanation)
    # ------------------------------------------------------------------

    def _security_checklist(self, module):
        return ModuleContent(
            module=module,
            title="Deployment Security Checklist",
            content_type="explanation",
            order=8,
            content=(
                "Before deploying a Django application to production, review "
                "this comprehensive security checklist. Django's manage.py "
                "check --deploy command catches many of these, but not all.\n\n"
                "General Settings:\n"
                "\u2022 DEBUG = False \u2014 Never run with DEBUG=True in production. It "
                "exposes stack traces, settings, and SQL queries.\n"
                "\u2022 SECRET_KEY \u2014 Use a strong, unique key (50+ random characters). "
                "Never commit it to version control. Load from environment "
                "variables or a secrets manager.\n"
                "\u2022 ALLOWED_HOSTS \u2014 Set to your actual domain names. Never use "
                "['*'] in production.\n\n"
                "HTTPS and Transport:\n"
                "\u2022 SECURE_SSL_REDIRECT = True \u2014 Redirect all HTTP to HTTPS.\n"
                "\u2022 SECURE_HSTS_SECONDS = 31536000 \u2014 Enable HSTS for 1 year.\n"
                "\u2022 SECURE_HSTS_INCLUDE_SUBDOMAINS = True\n"
                "\u2022 SECURE_HSTS_PRELOAD = True\n"
                "\u2022 SECURE_PROXY_SSL_HEADER \u2014 Set if behind a reverse proxy.\n\n"
                "Cookies:\n"
                "\u2022 SESSION_COOKIE_SECURE = True \u2014 HTTPS-only session cookie.\n"
                "\u2022 CSRF_COOKIE_SECURE = True \u2014 HTTPS-only CSRF cookie.\n"
                "\u2022 SESSION_COOKIE_HTTPONLY = True \u2014 No JavaScript access.\n"
                "\u2022 SESSION_COOKIE_AGE \u2014 Set a reasonable expiration.\n\n"
                "CSRF Protection:\n"
                "\u2022 CsrfViewMiddleware is in MIDDLEWARE.\n"
                "\u2022 All forms use {% csrf_token %}.\n"
                "\u2022 AJAX requests send the X-CSRFToken header.\n"
                "\u2022 CSRF_TRUSTED_ORIGINS lists your domains.\n"
                "\u2022 Minimize use of @csrf_exempt.\n\n"
                "XSS Prevention:\n"
                "\u2022 Never use |safe or mark_safe() with user input.\n"
                "\u2022 Sanitize any user-provided HTML with bleach or nh3.\n"
                "\u2022 Set Content-Security-Policy headers.\n"
                "\u2022 SECURE_BROWSER_XSS_FILTER = True.\n\n"
                "SQL Injection:\n"
                "\u2022 Use the ORM for all queries.\n"
                "\u2022 If using raw SQL, always use parameterized queries.\n"
                "\u2022 Never use string formatting with user input in queries.\n\n"
                "Clickjacking:\n"
                "\u2022 XFrameOptionsMiddleware is in MIDDLEWARE.\n"
                "\u2022 X_FRAME_OPTIONS = 'DENY' (or 'SAMEORIGIN' if needed).\n"
                "\u2022 Consider CSP frame-ancestors for more control.\n\n"
                "File Uploads:\n"
                "\u2022 Validate file types and sizes.\n"
                "\u2022 Never serve uploaded files from the same domain without "
                "scanning.\n"
                "\u2022 Store uploads outside the web root or use a CDN.\n"
                "\u2022 Set FILE_UPLOAD_MAX_MEMORY_SIZE appropriately.\n\n"
                "Admin Security:\n"
                "\u2022 Change the default admin URL from /admin/ to something "
                "unique.\n"
                "\u2022 Restrict admin access by IP if possible.\n"
                "\u2022 Use strong passwords and enable 2FA (django-otp or "
                "django-two-factor-auth).\n\n"
                "Dependencies:\n"
                "\u2022 Run pip audit or safety check regularly.\n"
                "\u2022 Enable Dependabot or Renovate for automated updates.\n"
                "\u2022 Pin dependency versions in requirements.txt.\n"
                "\u2022 Review changelogs before upgrading.\n\n"
                "Logging and Monitoring:\n"
                "\u2022 Log authentication failures and suspicious activity.\n"
                "\u2022 Set up alerts for unusual patterns.\n"
                "\u2022 Use Django's LOGGING setting to capture security events.\n\n"
                "Run the deployment check:\n"
                "  python manage.py check --deploy\n\n"
                "This command will warn you about any settings that are not "
                "production-ready. Fix every warning before going live."
            ),
        )

    # ==================================================================
    # Asynchronous Views and Tasks module (7.5)
    # ==================================================================

    def _seed_async_module(self):
        self.stdout.write("Seeding Asynchronous Views and Tasks module...")

        category, created = Category.objects.get_or_create(
            slug="async",
            defaults={
                "name": "Async",
                "icon": "arrow-path",
                "description": (
                    "Learn how to use asynchronous views, background tasks, "
                    "and real-time features in Django."
                ),
                "order": 13,
            },
        )
        self.stdout.write(
            f"  Category 'Async': {'Created' if created else 'Already exists'}"
        )

        module, created = Module.objects.get_or_create(
            slug="async-django",
            defaults={
                "title": "Asynchronous Views and Tasks",
                "description": (
                    "Master asynchronous programming in Django. Learn about "
                    "async views, compare sync vs async performance, integrate "
                    "Celery for background tasks, use Django Channels for "
                    "WebSocket support, and perform async database operations."
                ),
                "category": category,
                "difficulty": "advanced",
                "order": 5,
                "estimated_time": 50,
                "is_published": True,
            },
        )
        self.stdout.write(
            f"  Module 'Asynchronous Views and Tasks': "
            f"{'Created' if created else 'Already exists'}"
        )

        prereq = Module.objects.filter(slug="views-and-urls").first()
        if prereq:
            module.prerequisites.set([prereq])
            self.stdout.write("  Prerequisite set: Views and URLs")

        deleted_count, _ = ModuleContent.objects.filter(module=module).delete()
        if deleted_count:
            self.stdout.write(f"  Deleted {deleted_count} existing content sections")

        sections = self._build_async_sections(module)
        ModuleContent.objects.bulk_create(sections)
        self.stdout.write(
            self.style.SUCCESS(
                f"  Created {len(sections)} content sections. Done!"
            )
        )

    def _build_async_sections(self, module):
        return [
            self._async_what_is_async(module),
            self._async_views(module),
            self._async_comparison_demo(module),
            self._async_database_operations(module),
            self._async_celery_tasks(module),
            self._async_celery_patterns(module),
            self._async_channels(module),
            self._async_channels_examples(module),
        ]

    # ------------------------------------------------------------------
    # 1. What is Async in Django? (explanation)
    # ------------------------------------------------------------------

    def _async_what_is_async(self, module):
        return ModuleContent(
            module=module,
            title="What is Async in Django?",
            content_type="explanation",
            order=1,
            content=(
                "Django has supported asynchronous views and middleware since "
                "version 3.1, with async ORM support arriving in Django 4.1. "
                "This means you can now write views that handle multiple "
                "requests concurrently without blocking on I/O operations.\n\n"
                "ASGI vs WSGI:\n\n"
                "WSGI (Web Server Gateway Interface) is the traditional Python "
                "web server protocol. It processes one request at a time per "
                "worker. When a view waits for a database query or an external "
                "API call, the entire worker is blocked.\n\n"
                "ASGI (Asynchronous Server Gateway Interface) is the async "
                "counterpart. It allows a single worker to handle many requests "
                "concurrently. While one request waits for I/O, the worker can "
                "process other requests. Django ships with an ASGI application "
                "in your project's asgi.py file.\n\n"
                "The Event Loop:\n\n"
                "Async Python is built on an event loop (provided by asyncio). "
                "The event loop manages a queue of tasks (coroutines). When a "
                "coroutine hits an 'await' expression, it yields control back "
                "to the event loop, which can then run another coroutine. This "
                "cooperative multitasking is what makes async efficient for "
                "I/O-bound workloads.\n\n"
                "When to Use Async:\n\n"
                "Async views shine when your view spends most of its time "
                "waiting for I/O: database queries, HTTP API calls, file reads, "
                "or cache lookups. If your view is CPU-bound (heavy computation, "
                "image processing), async will not help because the computation "
                "blocks the event loop.\n\n"
                "Good candidates for async:\n"
                "\u2022 Views that call multiple external APIs\n"
                "\u2022 Views that perform several independent database queries\n"
                "\u2022 Long-polling or streaming responses\n"
                "\u2022 WebSocket connections\n\n"
                "Not ideal for async:\n"
                "\u2022 CPU-intensive computation (use Celery instead)\n"
                "\u2022 Simple CRUD views with a single DB query\n"
                "\u2022 Views that rely heavily on synchronous third-party libraries\n\n"
                "Key point: You can mix sync and async views in the same Django "
                "project. Django automatically wraps sync views in a thread when "
                "running under ASGI, so everything works together seamlessly."
            ),
        )

    # ------------------------------------------------------------------
    # 2. Async Views (code_example)
    # ------------------------------------------------------------------

    def _async_views(self, module):
        return ModuleContent(
            module=module,
            title="Async Views in Django",
            content_type="code_example",
            order=2,
            content=(
                "Django supports async function-based views, async class-based "
                "views, and async middleware. You can also bridge between sync "
                "and async code using sync_to_async and async_to_sync.\n\n"
                "An async view is simply a view function defined with "
                "'async def' instead of 'def'. Django detects this automatically "
                "and runs it on the async handler.\n\n"
                "For class-based views, you can make the HTTP method handlers "
                "(get, post, etc.) async by defining them with 'async def'.\n\n"
                "The sync_to_async adapter wraps a synchronous callable so it "
                "can be awaited in async code. This is essential for calling "
                "the Django ORM from async views (prior to Django 4.1) or for "
                "calling any synchronous library.\n\n"
                "The async_to_sync adapter does the reverse: it wraps an async "
                "callable so it can be called from synchronous code. Django "
                "uses this internally when running async views under WSGI."
            ),
            code_snippet=(
                "import asyncio\n"
                "import httpx\n"
                "from django.http import JsonResponse\n"
                "from django.views import View\n"
                "from asgiref.sync import sync_to_async, async_to_sync\n\n\n"
                "# --- Async Function-Based View ---\n\n"
                "async def async_dashboard(request):\n"
                "    \"\"\"Fetch data from multiple sources concurrently.\"\"\"\n"
                "    # Run multiple I/O operations at the same time\n"
                "    stats, notifications, weather = await asyncio.gather(\n"
                "        fetch_user_stats(request.user.id),\n"
                "        fetch_notifications(request.user.id),\n"
                "        fetch_weather('London'),\n"
                "    )\n"
                "    return JsonResponse({\n"
                "        'stats': stats,\n"
                "        'notifications': notifications,\n"
                "        'weather': weather,\n"
                "    })\n\n\n"
                "async def fetch_user_stats(user_id):\n"
                "    \"\"\"Simulate an async API call.\"\"\"\n"
                "    await asyncio.sleep(0.5)  # Simulates network delay\n"
                "    return {'posts': 42, 'followers': 128}\n\n\n"
                "async def fetch_notifications(user_id):\n"
                "    await asyncio.sleep(0.3)\n"
                "    return [{'msg': 'New comment on your post'}]\n\n\n"
                "async def fetch_weather(city):\n"
                "    await asyncio.sleep(0.4)\n"
                "    return {'city': city, 'temp': 18}\n\n\n"
                "# --- Async Class-Based View ---\n\n"
                "class AsyncArticleView(View):\n"
                "    async def get(self, request, slug):\n"
                "        article = await sync_to_async(\n"
                "            lambda: Article.objects.select_related('author').get(slug=slug)\n"
                "        )()\n"
                "        return JsonResponse({\n"
                "            'title': article.title,\n"
                "            'author': article.author.username,\n"
                "        })\n\n\n"
                "# --- Async Middleware ---\n\n"
                "class TimingMiddleware:\n"
                "    \"\"\"Async-compatible middleware that logs request duration.\"\"\"\n"
                "    async_capable = True\n"
                "    sync_capable = True\n\n"
                "    def __init__(self, get_response):\n"
                "        self.get_response = get_response\n"
                "        if asyncio.iscoroutinefunction(get_response):\n"
                "            self._is_async = True\n"
                "        else:\n"
                "            self._is_async = False\n\n"
                "    async def __acall__(self, request):\n"
                "        import time\n"
                "        start = time.perf_counter()\n"
                "        response = await self.get_response(request)\n"
                "        duration = time.perf_counter() - start\n"
                "        response['X-Request-Duration'] = f'{duration:.4f}s'\n"
                "        return response\n\n"
                "    def __call__(self, request):\n"
                "        if self._is_async:\n"
                "            return self.__acall__(request)\n"
                "        import time\n"
                "        start = time.perf_counter()\n"
                "        response = self.get_response(request)\n"
                "        duration = time.perf_counter() - start\n"
                "        response['X-Request-Duration'] = f'{duration:.4f}s'\n"
                "        return response\n\n\n"
                "# --- sync_to_async / async_to_sync ---\n\n"
                "# Wrapping a sync ORM call for use in an async view\n"
                "@sync_to_async\n"
                "def get_article_count():\n"
                "    return Article.objects.count()\n\n\n"
                "async def article_count_view(request):\n"
                "    count = await get_article_count()\n"
                "    return JsonResponse({'count': count})\n\n\n"
                "# Calling an async function from sync code\n"
                "fetch_sync = async_to_sync(fetch_weather)\n"
                "result = fetch_sync('Paris')  # Works in sync context"
            ),
        )

    # ------------------------------------------------------------------
    # 3. Sync vs Async Comparison Demo (demo)
    # ------------------------------------------------------------------

    def _async_comparison_demo(self, module):
        return ModuleContent(
            module=module,
            title="Sync vs Async Performance Comparison",
            content_type="demo",
            order=3,
            content=(
                "This demo compares synchronous and asynchronous execution of "
                "I/O-bound tasks. In the sync version, each task runs one after "
                "another. In the async version, all tasks run concurrently. "
                "Watch the timing difference to understand why async matters "
                "for I/O-heavy workloads."
            ),
            code_snippet=(
                "# Sync vs Async Performance Comparison\n"
                "# Pure Python demo using asyncio\n\n"
                "import asyncio\n"
                "import time\n\n\n"
                "# --- Simulated I/O operations ---\n\n"
                "def sync_fetch(name, delay):\n"
                "    \"\"\"Simulate a blocking I/O call (e.g., HTTP request, DB query).\"\"\"\n"
                "    print(f'  [SYNC] Starting {name} (will take {delay}s)...')\n"
                "    time.sleep(delay)\n"
                "    print(f'  [SYNC] Finished {name}')\n"
                "    return f'{name}: OK'\n\n\n"
                "async def async_fetch(name, delay):\n"
                "    \"\"\"Simulate a non-blocking I/O call.\"\"\"\n"
                "    print(f'  [ASYNC] Starting {name} (will take {delay}s)...')\n"
                "    await asyncio.sleep(delay)\n"
                "    print(f'  [ASYNC] Finished {name}')\n"
                "    return f'{name}: OK'\n\n\n"
                "# --- Sync approach: sequential execution ---\n\n"
                "def sync_dashboard():\n"
                "    \"\"\"Fetch all data sequentially (blocking).\"\"\"\n"
                "    results = []\n"
                "    results.append(sync_fetch('User Profile', 0.5))\n"
                "    results.append(sync_fetch('Recent Orders', 0.8))\n"
                "    results.append(sync_fetch('Notifications', 0.3))\n"
                "    results.append(sync_fetch('Recommendations', 0.6))\n"
                "    return results\n\n\n"
                "# --- Async approach: concurrent execution ---\n\n"
                "async def async_dashboard():\n"
                "    \"\"\"Fetch all data concurrently (non-blocking).\"\"\"\n"
                "    results = await asyncio.gather(\n"
                "        async_fetch('User Profile', 0.5),\n"
                "        async_fetch('Recent Orders', 0.8),\n"
                "        async_fetch('Notifications', 0.3),\n"
                "        async_fetch('Recommendations', 0.6),\n"
                "    )\n"
                "    return list(results)\n\n\n"
                "# === Run Sync Version ===\n"
                "print('=' * 55)\n"
                "print('  SYNCHRONOUS EXECUTION (sequential)')\n"
                "print('=' * 55)\n"
                "start = time.perf_counter()\n"
                "sync_results = sync_dashboard()\n"
                "sync_time = time.perf_counter() - start\n"
                "print(f'\\n  Total time: {sync_time:.2f}s')\n"
                "print(f'  Results: {sync_results}')\n\n"
                "# === Run Async Version ===\n"
                "print()\n"
                "print('=' * 55)\n"
                "print('  ASYNCHRONOUS EXECUTION (concurrent)')\n"
                "print('=' * 55)\n"
                "start = time.perf_counter()\n"
                "async_results = asyncio.run(async_dashboard())\n"
                "async_time = time.perf_counter() - start\n"
                "print(f'\\n  Total time: {async_time:.2f}s')\n"
                "print(f'  Results: {async_results}')\n\n"
                "# === Summary ===\n"
                "print()\n"
                "print('=' * 55)\n"
                "print('  COMPARISON SUMMARY')\n"
                "print('=' * 55)\n"
                "print(f'  Sync total:  {sync_time:.2f}s (0.5 + 0.8 + 0.3 + 0.6)')\n"
                "print(f'  Async total: {async_time:.2f}s (max of 0.5, 0.8, 0.3, 0.6)')\n"
                "speedup = sync_time / async_time if async_time > 0 else 0\n"
                "print(f'  Speedup:     {speedup:.1f}x faster with async')\n"
                "print()\n"
                "print('  Key insight: Async runs I/O tasks concurrently.')\n"
                "print('  The total time equals the SLOWEST task, not the SUM.')\n"
                "print('  Sync: 0.5+0.8+0.3+0.6 = 2.2s')\n"
                "print('  Async: max(0.5,0.8,0.3,0.6) = ~0.8s')"
            ),
        )

    # ------------------------------------------------------------------
    # 4. Async Database Operations (code_example)
    # ------------------------------------------------------------------

    def _async_database_operations(self, module):
        return ModuleContent(
            module=module,
            title="Async Database Operations",
            content_type="code_example",
            order=4,
            content=(
                "Django 4.1 introduced native async ORM support. You can now "
                "use async versions of common QuerySet methods directly in "
                "async views without wrapping them in sync_to_async.\n\n"
                "Async ORM methods available in Django 4.1+:\n"
                "\u2022 aget(), afirst(), alast() \u2014 retrieve single objects\n"
                "\u2022 acreate(), aupdate(), adelete() \u2014 write operations\n"
                "\u2022 acount(), aexists() \u2014 aggregation checks\n"
                "\u2022 abulk_create(), abulk_update() \u2014 bulk operations\n"
                "\u2022 aiterator() \u2014 async iteration over large querysets\n\n"
                "For QuerySet methods that don't have async variants yet, use "
                "sync_to_async to wrap the synchronous call. Always use "
                "thread_sensitive=True (the default) when wrapping ORM calls.\n\n"
                "Async iterators let you loop over querysets without loading "
                "everything into memory, which is useful for streaming responses "
                "or processing large datasets."
            ),
            code_snippet=(
                "from django.http import JsonResponse, StreamingHttpResponse\n"
                "from asgiref.sync import sync_to_async\n\n\n"
                "# --- Django 4.1+ Async ORM Methods ---\n\n"
                "async def get_article(request, pk):\n"
                "    \"\"\"Use aget() for async single-object retrieval.\"\"\"\n"
                "    try:\n"
                "        article = await Article.objects.aget(pk=pk)\n"
                "        return JsonResponse({\n"
                "            'title': article.title,\n"
                "            'content': article.content,\n"
                "        })\n"
                "    except Article.DoesNotExist:\n"
                "        return JsonResponse({'error': 'Not found'}, status=404)\n\n\n"
                "async def create_article(request):\n"
                "    \"\"\"Use acreate() for async object creation.\"\"\"\n"
                "    article = await Article.objects.acreate(\n"
                "        title='Async in Django',\n"
                "        content='Learning async ORM operations.',\n"
                "        author=request.user,\n"
                "    )\n"
                "    return JsonResponse({'id': article.pk, 'title': article.title})\n\n\n"
                "async def article_stats(request):\n"
                "    \"\"\"Use acount() and aexists() for async checks.\"\"\"\n"
                "    total = await Article.objects.acount()\n"
                "    has_drafts = await Article.objects.filter(status='draft').aexists()\n"
                "    return JsonResponse({'total': total, 'has_drafts': has_drafts})\n\n\n"
                "# --- sync_to_async for Complex Queries ---\n\n"
                "@sync_to_async\n"
                "def get_articles_with_authors():\n"
                "    \"\"\"Wrap complex ORM queries that lack async variants.\"\"\"\n"
                "    return list(\n"
                "        Article.objects\n"
                "        .select_related('author')\n"
                "        .prefetch_related('tags')\n"
                "        .filter(is_published=True)\n"
                "        .order_by('-created_at')[:20]\n"
                "    )\n\n\n"
                "async def article_list(request):\n"
                "    articles = await get_articles_with_authors()\n"
                "    return JsonResponse({\n"
                "        'articles': [\n"
                "            {'title': a.title, 'author': a.author.username}\n"
                "            for a in articles\n"
                "        ]\n"
                "    })\n\n\n"
                "# --- Async Iterators ---\n\n"
                "async def stream_articles(request):\n"
                "    \"\"\"Stream articles using async iteration.\"\"\"\n"
                "    async def article_generator():\n"
                "        async for article in Article.objects.all().aiterator(chunk_size=100):\n"
                "            yield f'{article.pk},{article.title}\\n'\n\n"
                "    return StreamingHttpResponse(\n"
                "        article_generator(),\n"
                "        content_type='text/csv',\n"
                "    )\n\n\n"
                "# --- Async Bulk Operations ---\n\n"
                "async def bulk_publish(request):\n"
                "    \"\"\"Bulk update using async ORM.\"\"\"\n"
                "    count = await Article.objects.filter(\n"
                "        status='draft',\n"
                "        author=request.user,\n"
                "    ).aupdate(status='published')\n"
                "    return JsonResponse({'published': count})"
            ),
        )

    # ------------------------------------------------------------------
    # 5. Celery Tasks (code_example)
    # ------------------------------------------------------------------

    def _async_celery_tasks(self, module):
        return ModuleContent(
            module=module,
            title="Background Tasks with Celery",
            content_type="code_example",
            order=5,
            content=(
                "Celery is the standard solution for background task processing "
                "in Django. While async views handle concurrent I/O within a "
                "request, Celery handles work that should happen outside the "
                "request-response cycle entirely.\n\n"
                "Core concepts:\n\n"
                "Broker \u2014 A message queue (Redis or RabbitMQ) that holds tasks "
                "waiting to be executed.\n\n"
                "Worker \u2014 A separate process that picks tasks from the broker "
                "and executes them.\n\n"
                "Result Backend \u2014 Optional storage (Redis, database) where task "
                "results are saved so you can check their status later.\n\n"
                "@shared_task \u2014 The decorator that turns a Python function into "
                "a Celery task. Use shared_task instead of app.task so your "
                "tasks work with any Celery app instance.\n\n"
                "Task Chaining \u2014 Celery provides primitives (chain, group, "
                "chord) to compose complex workflows from simple tasks.\n\n"
                "Periodic Tasks \u2014 Celery Beat is a scheduler that sends tasks "
                "at regular intervals (like cron jobs).\n\n"
                "Error Handling \u2014 Tasks can be configured to retry on failure "
                "with exponential backoff, max retries, and custom error handlers."
            ),
            code_snippet=(
                "# --- Celery Configuration (config/celery.py) ---\n\n"
                "import os\n"
                "from celery import Celery\n\n"
                "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')\n\n"
                "app = Celery('myproject')\n"
                "app.config_from_object('django.conf:settings', namespace='CELERY')\n"
                "app.autodiscover_tasks()  # Finds tasks.py in each app\n\n\n"
                "# --- settings.py ---\n\n"
                "CELERY_BROKER_URL = 'redis://localhost:6379/0'\n"
                "CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'\n"
                "CELERY_ACCEPT_CONTENT = ['json']\n"
                "CELERY_TASK_SERIALIZER = 'json'\n"
                "CELERY_RESULT_SERIALIZER = 'json'\n"
                "CELERY_TIMEZONE = 'UTC'\n\n\n"
                "# --- Basic Tasks (apps/myapp/tasks.py) ---\n\n"
                "from celery import shared_task\n\n\n"
                "@shared_task\n"
                "def add(x, y):\n"
                "    \"\"\"Simple task example.\"\"\"\n"
                "    return x + y\n\n\n"
                "@shared_task(bind=True, max_retries=3)\n"
                "def send_email(self, to, subject, body):\n"
                "    \"\"\"Task with retry logic.\"\"\"\n"
                "    try:\n"
                "        # send_mail(subject, body, 'noreply@example.com', [to])\n"
                "        print(f'Email sent to {to}')\n"
                "    except Exception as exc:\n"
                "        # Retry with exponential backoff\n"
                "        raise self.retry(exc=exc, countdown=2 ** self.request.retries)\n\n\n"
                "# --- Task Chaining ---\n\n"
                "from celery import chain, group, chord\n\n"
                "# Chain: run tasks sequentially, passing results\n"
                "workflow = chain(\n"
                "    fetch_data.s('https://api.example.com/data'),\n"
                "    process_data.s(),\n"
                "    save_results.s(),\n"
                ")\n"
                "workflow.delay()  # Starts the chain\n\n"
                "# Group: run tasks in parallel\n"
                "batch = group(\n"
                "    send_email.s(email, 'Hello', 'Welcome!')\n"
                "    for email in ['a@test.com', 'b@test.com', 'c@test.com']\n"
                ")\n"
                "batch.delay()  # All emails sent concurrently\n\n"
                "# Chord: parallel tasks + callback when all finish\n"
                "callback = summarize_results.s()\n"
                "chord([\n"
                "    process_chunk.s(chunk)\n"
                "    for chunk in data_chunks\n"
                "])(callback)\n\n\n"
                "# --- Periodic Tasks (Celery Beat) ---\n\n"
                "from celery.schedules import crontab\n\n"
                "app.conf.beat_schedule = {\n"
                "    'cleanup-every-night': {\n"
                "        'task': 'myapp.tasks.cleanup_old_records',\n"
                "        'schedule': crontab(hour=2, minute=0),\n"
                "    },\n"
                "    'send-digest-every-monday': {\n"
                "        'task': 'myapp.tasks.send_weekly_digest',\n"
                "        'schedule': crontab(hour=9, minute=0, day_of_week=1),\n"
                "    },\n"
                "    'check-health-every-5-min': {\n"
                "        'task': 'myapp.tasks.health_check',\n"
                "        'schedule': 300.0,  # Every 300 seconds\n"
                "    },\n"
                "}\n\n\n"
                "# --- Calling Tasks ---\n\n"
                "# .delay() is shorthand for .apply_async()\n"
                "add.delay(4, 6)\n\n"
                "# .apply_async() gives more control\n"
                "send_email.apply_async(\n"
                "    args=['user@example.com', 'Hello', 'Welcome!'],\n"
                "    countdown=60,       # Wait 60 seconds before executing\n"
                "    expires=3600,        # Expire if not executed within 1 hour\n"
                "    retry=True,\n"
                "    retry_policy={'max_retries': 3},\n"
                ")\n\n"
                "# Check task result\n"
                "result = add.delay(4, 6)\n"
                "print(result.id)        # Task UUID\n"
                "print(result.ready())   # True when complete\n"
                "print(result.get(timeout=10))  # Wait for result (returns 10)"
            ),
        )

    # ------------------------------------------------------------------
    # 6. Celery Patterns (code_example)
    # ------------------------------------------------------------------

    def _async_celery_patterns(self, module):
        return ModuleContent(
            module=module,
            title="Common Celery Patterns",
            content_type="code_example",
            order=6,
            content=(
                "Here are practical Celery patterns you will use in real Django "
                "projects. These cover the most common background processing "
                "needs: sending emails, processing file uploads, generating "
                "reports, and rate limiting.\n\n"
                "Each pattern shows the task definition and how to call it from "
                "a Django view. Notice that the view returns immediately while "
                "the heavy work happens in the background."
            ),
            code_snippet=(
                "from celery import shared_task\n"
                "from django.core.mail import send_mail\n"
                "from django.http import JsonResponse\n\n\n"
                "# === Pattern 1: Sending Emails in Background ===\n\n"
                "@shared_task(bind=True, max_retries=3)\n"
                "def send_welcome_email(self, user_id):\n"
                "    \"\"\"Send welcome email after user registration.\"\"\"\n"
                "    try:\n"
                "        user = User.objects.get(pk=user_id)\n"
                "        send_mail(\n"
                "            subject='Welcome!',\n"
                "            message=f'Hello {user.username}, welcome aboard!',\n"
                "            from_email='noreply@example.com',\n"
                "            recipient_list=[user.email],\n"
                "        )\n"
                "        return f'Email sent to {user.email}'\n"
                "    except Exception as exc:\n"
                "        raise self.retry(exc=exc, countdown=60)\n\n\n"
                "def register_view(request):\n"
                "    user = User.objects.create_user(...)\n"
                "    send_welcome_email.delay(user.id)  # Non-blocking\n"
                "    return JsonResponse({'status': 'registered'})\n\n\n"
                "# === Pattern 2: Processing File Uploads ===\n\n"
                "@shared_task\n"
                "def process_uploaded_file(file_path):\n"
                "    \"\"\"Process an uploaded file (resize image, parse CSV, etc.).\"\"\"\n"
                "    import csv\n"
                "    results = []\n"
                "    with open(file_path, 'r') as f:\n"
                "        reader = csv.DictReader(f)\n"
                "        for row in reader:\n"
                "            # Process each row\n"
                "            results.append(row)\n"
                "    # Update database with results\n"
                "    ImportJob.objects.filter(file_path=file_path).update(\n"
                "        status='completed',\n"
                "        row_count=len(results),\n"
                "    )\n"
                "    return f'Processed {len(results)} rows'\n\n\n"
                "def upload_view(request):\n"
                "    file = request.FILES['data']\n"
                "    path = save_uploaded_file(file)\n"
                "    process_uploaded_file.delay(path)  # Process in background\n"
                "    return JsonResponse({'status': 'processing'})\n\n\n"
                "# === Pattern 3: Generating Reports ===\n\n"
                "@shared_task(time_limit=300)  # 5-minute timeout\n"
                "def generate_monthly_report(year, month):\n"
                "    \"\"\"Generate a report that may take several minutes.\"\"\"\n"
                "    orders = Order.objects.filter(\n"
                "        created_at__year=year,\n"
                "        created_at__month=month,\n"
                "    )\n"
                "    report = {\n"
                "        'total_orders': orders.count(),\n"
                "        'total_revenue': sum(o.total for o in orders),\n"
                "        'avg_order_value': orders.aggregate(Avg('total'))['total__avg'],\n"
                "    }\n"
                "    Report.objects.create(data=report, period=f'{year}-{month}')\n"
                "    return report\n\n\n"
                "# === Pattern 4: Rate Limiting ===\n\n"
                "@shared_task(rate_limit='10/m')  # Max 10 per minute\n"
                "def call_external_api(endpoint, payload):\n"
                "    \"\"\"Rate-limited API calls to avoid hitting quotas.\"\"\"\n"
                "    import httpx\n"
                "    response = httpx.post(endpoint, json=payload, timeout=30)\n"
                "    return response.json()\n\n\n"
                "@shared_task(\n"
                "    bind=True,\n"
                "    autoretry_for=(ConnectionError, TimeoutError),\n"
                "    retry_backoff=True,       # Exponential backoff\n"
                "    retry_backoff_max=600,     # Max 10 minutes between retries\n"
                "    retry_jitter=True,         # Add randomness to avoid thundering herd\n"
                "    max_retries=5,\n"
                ")\n"
                "def resilient_api_call(self, url):\n"
                "    \"\"\"Task with automatic retry and exponential backoff.\"\"\"\n"
                "    import httpx\n"
                "    response = httpx.get(url, timeout=15)\n"
                "    response.raise_for_status()\n"
                "    return response.json()"
            ),
        )

    # ------------------------------------------------------------------
    # 7. Django Channels (code_example)
    # ------------------------------------------------------------------

    def _async_channels(self, module):
        return ModuleContent(
            module=module,
            title="WebSockets with Django Channels",
            content_type="code_example",
            order=7,
            content=(
                "Django Channels extends Django to handle WebSockets, long-poll "
                "HTTP, and other protocols that require persistent connections. "
                "It builds on Django's native ASGI support.\n\n"
                "Core concepts:\n\n"
                "Consumer \u2014 The Channels equivalent of a Django view. A consumer "
                "handles WebSocket connections: connect, receive messages, and "
                "disconnect. Consumers can be sync or async.\n\n"
                "Routing \u2014 Like Django's URL routing but for WebSocket paths. "
                "You map URL patterns to consumer classes.\n\n"
                "Channel Layer \u2014 An optional backend (usually Redis) that lets "
                "consumers communicate with each other. This enables features "
                "like broadcasting a message to all connected clients.\n\n"
                "Groups \u2014 Named sets of channels. You add a consumer's channel "
                "to a group, then send messages to the entire group. This is "
                "how you implement chat rooms or live notifications.\n\n"
                "WebSocket Protocol:\n"
                "1. Client sends HTTP upgrade request\n"
                "2. Server accepts and upgrades to WebSocket\n"
                "3. Both sides can send messages at any time\n"
                "4. Either side can close the connection"
            ),
            code_snippet=(
                "# --- Installation ---\n"
                "# pip install channels channels-redis\n\n"
                "# --- settings.py ---\n\n"
                "INSTALLED_APPS = [\n"
                "    'daphne',  # ASGI server (add before django apps)\n"
                "    'channels',\n"
                "    # ... other apps\n"
                "]\n\n"
                "ASGI_APPLICATION = 'config.asgi.application'\n\n"
                "CHANNEL_LAYERS = {\n"
                "    'default': {\n"
                "        'BACKEND': 'channels_redis.core.RedisChannelLayer',\n"
                "        'CONFIG': {\n"
                "            'hosts': [('127.0.0.1', 6379)],\n"
                "        },\n"
                "    },\n"
                "}\n\n\n"
                "# --- config/asgi.py ---\n\n"
                "import os\n"
                "from channels.auth import AuthMiddlewareStack\n"
                "from channels.routing import ProtocolTypeRouter, URLRouter\n"
                "from django.core.asgi import get_asgi_application\n"
                "import chat.routing\n\n"
                "os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')\n\n"
                "application = ProtocolTypeRouter({\n"
                "    'http': get_asgi_application(),\n"
                "    'websocket': AuthMiddlewareStack(\n"
                "        URLRouter(\n"
                "            chat.routing.websocket_urlpatterns\n"
                "        )\n"
                "    ),\n"
                "})\n\n\n"
                "# --- chat/routing.py ---\n\n"
                "from django.urls import re_path\n"
                "from . import consumers\n\n"
                "websocket_urlpatterns = [\n"
                "    re_path(r'ws/chat/(?P<room_name>\\w+)/$', consumers.ChatConsumer.as_asgi()),\n"
                "]\n\n\n"
                "# --- Basic Async Consumer ---\n\n"
                "import json\n"
                "from channels.generic.websocket import AsyncWebsocketConsumer\n\n\n"
                "class ChatConsumer(AsyncWebsocketConsumer):\n"
                "    async def connect(self):\n"
                "        self.room_name = self.scope['url_route']['kwargs']['room_name']\n"
                "        self.room_group_name = f'chat_{self.room_name}'\n\n"
                "        # Join room group\n"
                "        await self.channel_layer.group_add(\n"
                "            self.room_group_name,\n"
                "            self.channel_name,\n"
                "        )\n"
                "        await self.accept()\n"
                "        await self.send(text_data=json.dumps({\n"
                "            'type': 'system',\n"
                "            'message': f'Connected to room: {self.room_name}',\n"
                "        }))\n\n"
                "    async def disconnect(self, close_code):\n"
                "        # Leave room group\n"
                "        await self.channel_layer.group_discard(\n"
                "            self.room_group_name,\n"
                "            self.channel_name,\n"
                "        )\n\n"
                "    async def receive(self, text_data):\n"
                "        data = json.loads(text_data)\n"
                "        message = data['message']\n"
                "        username = self.scope['user'].username or 'Anonymous'\n\n"
                "        # Broadcast to room group\n"
                "        await self.channel_layer.group_send(\n"
                "            self.room_group_name,\n"
                "            {\n"
                "                'type': 'chat_message',\n"
                "                'message': message,\n"
                "                'username': username,\n"
                "            },\n"
                "        )\n\n"
                "    async def chat_message(self, event):\n"
                "        \"\"\"Handler for messages sent to the group.\"\"\"\n"
                "        await self.send(text_data=json.dumps({\n"
                "            'type': 'message',\n"
                "            'message': event['message'],\n"
                "            'username': event['username'],\n"
                "        }))"
            ),
        )

    # ------------------------------------------------------------------
    # 8. Channels Practical Examples (code_example)
    # ------------------------------------------------------------------

    def _async_channels_examples(self, module):
        return ModuleContent(
            module=module,
            title="Channels Practical Examples",
            content_type="code_example",
            order=8,
            content=(
                "Here are practical examples of Django Channels in action. "
                "These patterns cover the most common real-time features: "
                "chat rooms, live notifications, and real-time dashboard "
                "updates.\n\n"
                "Each example shows the consumer (server-side) and the "
                "JavaScript client code needed to connect."
            ),
            code_snippet=(
                "import json\n"
                "from channels.generic.websocket import AsyncWebsocketConsumer\n"
                "from channels.db import database_sync_to_async\n\n\n"
                "# === Example 1: Chat Room with Message History ===\n\n"
                "class ChatRoomConsumer(AsyncWebsocketConsumer):\n"
                "    async def connect(self):\n"
                "        self.room_name = self.scope['url_route']['kwargs']['room']\n"
                "        self.room_group = f'chat_{self.room_name}'\n\n"
                "        await self.channel_layer.group_add(self.room_group, self.channel_name)\n"
                "        await self.accept()\n\n"
                "        # Send recent message history\n"
                "        history = await self.get_recent_messages()\n"
                "        await self.send(text_data=json.dumps({\n"
                "            'type': 'history',\n"
                "            'messages': history,\n"
                "        }))\n\n"
                "    async def receive(self, text_data):\n"
                "        data = json.loads(text_data)\n"
                "        message = data['message']\n"
                "        user = self.scope['user']\n\n"
                "        # Save to database\n"
                "        await self.save_message(user.id, message)\n\n"
                "        # Broadcast to room\n"
                "        await self.channel_layer.group_send(self.room_group, {\n"
                "            'type': 'chat_message',\n"
                "            'message': message,\n"
                "            'username': user.username,\n"
                "        })\n\n"
                "    async def chat_message(self, event):\n"
                "        await self.send(text_data=json.dumps(event))\n\n"
                "    async def disconnect(self, close_code):\n"
                "        await self.channel_layer.group_discard(self.room_group, self.channel_name)\n\n"
                "    @database_sync_to_async\n"
                "    def get_recent_messages(self):\n"
                "        messages = Message.objects.filter(\n"
                "            room=self.room_name\n"
                "        ).select_related('user').order_by('-created')[:50]\n"
                "        return [\n"
                "            {'username': m.user.username, 'message': m.text}\n"
                "            for m in reversed(messages)\n"
                "        ]\n\n"
                "    @database_sync_to_async\n"
                "    def save_message(self, user_id, text):\n"
                "        Message.objects.create(room=self.room_name, user_id=user_id, text=text)\n\n\n"
                "# === Example 2: Live Notifications ===\n\n"
                "class NotificationConsumer(AsyncWebsocketConsumer):\n"
                "    async def connect(self):\n"
                "        self.user = self.scope['user']\n"
                "        if self.user.is_anonymous:\n"
                "            await self.close()\n"
                "            return\n\n"
                "        self.group_name = f'notifications_{self.user.id}'\n"
                "        await self.channel_layer.group_add(self.group_name, self.channel_name)\n"
                "        await self.accept()\n\n"
                "        # Send unread count on connect\n"
                "        count = await self.get_unread_count()\n"
                "        await self.send(text_data=json.dumps({\n"
                "            'type': 'unread_count',\n"
                "            'count': count,\n"
                "        }))\n\n"
                "    async def disconnect(self, close_code):\n"
                "        if hasattr(self, 'group_name'):\n"
                "            await self.channel_layer.group_discard(\n"
                "                self.group_name, self.channel_name\n"
                "            )\n\n"
                "    async def new_notification(self, event):\n"
                "        \"\"\"Called when a notification is sent to this user's group.\"\"\"\n"
                "        await self.send(text_data=json.dumps({\n"
                "            'type': 'notification',\n"
                "            'title': event['title'],\n"
                "            'message': event['message'],\n"
                "        }))\n\n"
                "    @database_sync_to_async\n"
                "    def get_unread_count(self):\n"
                "        return Notification.objects.filter(\n"
                "            user=self.user, read=False\n"
                "        ).count()\n\n\n"
                "# Sending a notification from anywhere in Django:\n"
                "from channels.layers import get_channel_layer\n"
                "from asgiref.sync import async_to_sync\n\n"
                "def send_notification(user_id, title, message):\n"
                "    channel_layer = get_channel_layer()\n"
                "    async_to_sync(channel_layer.group_send)(\n"
                "        f'notifications_{user_id}',\n"
                "        {\n"
                "            'type': 'new_notification',\n"
                "            'title': title,\n"
                "            'message': message,\n"
                "        },\n"
                "    )\n\n\n"
                "# === Example 3: Real-Time Dashboard Updates ===\n\n"
                "class DashboardConsumer(AsyncWebsocketConsumer):\n"
                "    async def connect(self):\n"
                "        self.group_name = 'dashboard_updates'\n"
                "        await self.channel_layer.group_add(self.group_name, self.channel_name)\n"
                "        await self.accept()\n\n"
                "    async def disconnect(self, close_code):\n"
                "        await self.channel_layer.group_discard(\n"
                "            self.group_name, self.channel_name\n"
                "        )\n\n"
                "    async def dashboard_update(self, event):\n"
                "        \"\"\"Push real-time metric updates to connected clients.\"\"\"\n"
                "        await self.send(text_data=json.dumps({\n"
                "            'type': 'update',\n"
                "            'metric': event['metric'],\n"
                "            'value': event['value'],\n"
                "            'timestamp': event['timestamp'],\n"
                "        }))\n\n\n"
                "# --- JavaScript Client Examples ---\n\n"
                "# // Chat room client\n"
                "# const chatSocket = new WebSocket(\n"
                "#     'ws://' + window.location.host + '/ws/chat/general/'\n"
                "# );\n"
                "# chatSocket.onmessage = (e) => {\n"
                "#     const data = JSON.parse(e.data);\n"
                "#     console.log(data.username + ': ' + data.message);\n"
                "# };\n"
                "# chatSocket.send(JSON.stringify({'message': 'Hello!'}));\n"
                "#\n"
                "# // Notification client\n"
                "# const notifSocket = new WebSocket(\n"
                "#     'ws://' + window.location.host + '/ws/notifications/'\n"
                "# );\n"
                "# notifSocket.onmessage = (e) => {\n"
                "#     const data = JSON.parse(e.data);\n"
                "#     if (data.type === 'notification') {\n"
                "#         showToast(data.title, data.message);\n"
                "#     }\n"
                "# };"
            ),
        )
