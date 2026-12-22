from base_task_agent import TaskAgent
from acceptance_policies import PriorityPolicy
from task_choice_policies import OwnColourFirstPolicy

# An agent that prioritises tasks of its own colour.
#
# It will work on tasks of any colour it is able to do (see add_colour), but
# only takes on a task of another colour when there are no tasks of its own
# colour to work on.  Once it has started a task it finishes it, even if a
# task of its own colour appears in the meantime.
#
# It only accepts responsibility for tasks it will actually work on: it
# always accepts tasks of its own colour, but accepts a task of another
# colour only when it has no own-colour task available and is not already
# committed to another task.
#
# Accepting is PriorityPolicy (acceptance_policies.py), and choosing which
# accepted task to work on is OwnColourFirstPolicy (task_choice_policies.py).
class PriorityTaskAgent(TaskAgent):
    def __init__(self, env, name, colour, acceptance_policy=None, choice_policy=None):
        super().__init__(env, name, colour,
                         acceptance_policy if acceptance_policy is not None else PriorityPolicy(),
                         choice_policy if choice_policy is not None else OwnColourFirstPolicy())
