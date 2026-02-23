"""
Expose IndicQA multilingual tasks for backends that don't load multilingual tasks by default.
"""

from lighteval.tasks.multilingual.tasks.indicqa import TASKS_TABLE

# Export the tasks table so lighteval can find it
__all__ = ["TASKS_TABLE"]
