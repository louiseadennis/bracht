# What a task agent knows, as plain data, for its policies
# (acceptance_policies.py and task_generation_policies.py).  Policies decide
# only from an AgentView, so that a policy could equally be a hand-coded
# strategy or, later, a language model given the view as a prompt.
#
# The view is about the agent's responsibilities - one ItemResponsibility for
# each item of work (e.g. green_task_3) the agent knows about - not about the
# tasks (actions) it generates.

from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple


@dataclass(frozen=True)
class ResponsibilityInfo:
    name: str
    colour: str
    assigned: Tuple[str, ...]   # agents this agent believes are assigned it
    done: bool                  # whether the item it is about is done


@dataclass
class AgentView:
    agent: str                  # this agent's name
    own_colour: str
    colours: Tuple[str, ...]    # every colour this agent can do
    iteration: int
    working_on: Optional[str]   # the unfinished responsibility the agent is
                                # working on, if any
    responsibilities: List[ResponsibilityInfo]
    log: Callable[[str], None] = field(default=lambda s: None, repr=False, compare=False)

    def find(self, name):
        for r in self.responsibilities:
            if r.name == name:
                return r
        return None

    # Unfinished responsibilities assigned to this agent.
    def my_responsibilities(self):
        return [r for r in self.responsibilities if self.agent in r.assigned and not r.done]

    # Unfinished responsibilities of this agent's own colour assigned to it.
    def own_responsibilities_held(self):
        return sum(1 for r in self.my_responsibilities() if r.colour == self.own_colour)

    # Is there a responsibility of our own colour that we could take on or
    # are holding: not done, and either unassigned or assigned to us?
    def own_colour_responsibility_available(self):
        return any(r.colour == self.own_colour and not r.done
                   and (not r.assigned or self.agent in r.assigned)
                   for r in self.responsibilities)

    # Are we working on, or assigned to, a responsibility that is not done?
    def committed(self):
        return self.working_on is not None or bool(self.my_responsibilities())
