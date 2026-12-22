from base_task_agent import TaskAgent
from acceptance_policies import PriorityPolicy
from task_generation_policies import WorkOnOwnColourFirstPolicy

# An agent that prioritises tasks of its own colour.
#
# It can take on responsibilities of any colour it is able to do (see
# add_colour), but only takes on one of another colour when there is none of
# its own colour to work on.  Once it has started working on a responsibility
# it finishes it, even if one of its own colour appears in the meantime.
#
# It only accepts responsibilities it will actually work on: it always
# accepts those of its own colour, but accepts one of another colour only
# when it has no own-colour responsibility available and is not already
# committed to another.
#
# Accepting is PriorityPolicy (acceptance_policies.py), and generating tasks
# is WorkOnOwnColourFirstPolicy (task_generation_policies.py).
class PriorityTaskAgent(TaskAgent):
    def __init__(self, env, name, colour, acceptance_policy=None, task_policy=None):
        super().__init__(env, name, colour,
                         acceptance_policy if acceptance_policy is not None else PriorityPolicy(),
                         task_policy if task_policy is not None else WorkOnOwnColourFirstPolicy())
