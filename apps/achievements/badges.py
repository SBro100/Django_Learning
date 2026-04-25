"""
Badge definitions registry.

Maps badge slugs to their criteria for easy reference in the
badge-checking logic. Import from here rather than querying the
database when you just need to know what criteria a badge requires.

Usage::

    from apps.achievements.badges import BADGE_DEFINITIONS, BADGES_BY_TYPE

    # Look up a single badge's criteria
    criteria = BADGE_DEFINITIONS['first-steps']['criteria']

    # Iterate over all module_completion badges
    for slug, info in BADGES_BY_TYPE['module_completion'].items():
        ...
"""

BADGE_DEFINITIONS = {
    # ── Module Completion ────────────────────────────────────────
    'first-steps': {
        'name': 'First Steps',
        'description': 'Complete your first module.',
        'icon': '🎯',
        'badge_type': 'module_completion',
        'criteria': {'modules_completed': 1},
        'points': 10,
    },
    'getting-started': {
        'name': 'Getting Started',
        'description': 'Complete 3 modules.',
        'icon': '🚀',
        'badge_type': 'module_completion',
        'criteria': {'modules_completed': 3},
        'points': 25,
    },
    'halfway-there': {
        'name': 'Halfway There',
        'description': 'Complete 7 modules.',
        'icon': '⭐',
        'badge_type': 'module_completion',
        'criteria': {'modules_completed': 7},
        'points': 50,
    },
    'module-master': {
        'name': 'Module Master',
        'description': 'Complete all modules.',
        'icon': '🏆',
        'badge_type': 'module_completion',
        'criteria': {'modules_completed': 'all'},
        'points': 100,
    },

    # ── Level Completion ─────────────────────────────────────────
    'beginner-graduate': {
        'name': 'Beginner Graduate',
        'description': 'Complete all beginner modules.',
        'icon': '🌱',
        'badge_type': 'level_completion',
        'criteria': {'difficulty': 'beginner', 'all_completed': True},
        'points': 50,
    },
    'intermediate-scholar': {
        'name': 'Intermediate Scholar',
        'description': 'Complete all intermediate modules.',
        'icon': '📚',
        'badge_type': 'level_completion',
        'criteria': {'difficulty': 'intermediate', 'all_completed': True},
        'points': 75,
    },
    'advanced-expert': {
        'name': 'Advanced Expert',
        'description': 'Complete all advanced modules.',
        'icon': '🎓',
        'badge_type': 'level_completion',
        'criteria': {'difficulty': 'advanced', 'all_completed': True},
        'points': 100,
    },

    # ── Streak ───────────────────────────────────────────────────
    'consistent-learner': {
        'name': 'Consistent Learner',
        'description': 'Learn 3 days in a row.',
        'icon': '🔥',
        'badge_type': 'streak',
        'criteria': {'streak_days': 3},
        'points': 30,
    },
    'week-warrior': {
        'name': 'Week Warrior',
        'description': 'Learn 7 days in a row.',
        'icon': '💪',
        'badge_type': 'streak',
        'criteria': {'streak_days': 7},
        'points': 60,
    },

    # ── Special ──────────────────────────────────────────────────
    'code-runner': {
        'name': 'Code Runner',
        'description': 'Execute 10 code snippets.',
        'icon': '⚡',
        'badge_type': 'special',
        'criteria': {'code_executions': 10},
        'points': 20,
    },
    'explorer': {
        'name': 'Explorer',
        'description': 'View modules from all difficulty levels.',
        'icon': '🧭',
        'badge_type': 'special',
        'criteria': {'explored_all_levels': True},
        'points': 15,
    },
}

# Convenience: badges grouped by type
BADGES_BY_TYPE = {}
for _slug, _info in BADGE_DEFINITIONS.items():
    BADGES_BY_TYPE.setdefault(_info['badge_type'], {})[_slug] = _info
