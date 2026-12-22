# What a task agent knows, as plain data, for its policies (acceptance_policies.py
# and task_choice_policies.py).  Policies decide only from a TaskView, so that
# a policy could equally be a hand-coded strategy or, later, a language model
# given the view as a prompt.

from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple


@dataclass(frozen=True)
class TaskInfo:
    name: str
    colour: str
    assigned: Tuple[str, ...]   # agents this agent believes are assigned it
    done: bool


@dataclass
class TaskView:
    agent: str                  # this agent's name
    own_colour: str
    colours: Tuple[str, ...]    # every colour this agent can do
    iteration: int
    current_task: Optional[str] # the unfinished task being worked on, if any
    tasks: List[TaskInfo]       # every individual task the agent knows about
    log: Callable[[str], None] = field(default=lambda s: None, repr=False, compare=False)

    def find(self, name):
        for t in self.tasks:
            if t.name == name:
                return t
        return None

    # Unfinished tasks assigned to this agent.
    def mine(self):
        return [t for t in self.tasks if self.agent in t.assigned and not t.done]

    # Unfinished tasks of this agent's own colour assigned to it.
    def own_tasks_held(self):
        return sum(1 for t in self.mine() if t.colour == self.own_colour)

    # Is there a task of our own colour that we could work on: not done, and
    # either unassigned or assigned to us?
    def own_colour_task_available(self):
        return any(t.colour == self.own_colour and not t.done
                   and (not t.assigned or self.agent in t.assigned)
                   for t in self.tasks)

    # Are we working on, or assigned to, a task that is not done?
    def committed(self):
        return self.current_task is not None or bool(self.mine())
