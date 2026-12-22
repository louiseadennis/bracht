# Acceptance policies for task agents.
#
# In the theory (see stage 1 of ResponsibilityAgent.process_stage):
#   Accepted    = {r | r \in U \land (self, r) \in C \land want_to_accept(r)}
#   NotAccepted = {r | (self, r) \in A_3 \land do_not_want_to_accept(r)}
# A policy supplies want_to_accept and do_not_want_to_accept for individual
# tasks.  It decides only from a TaskView - a plain description of what the
# agent knows - so that a policy could equally be a hand-coded strategy or,
# later, a language model given the view as a prompt.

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


class AcceptancePolicy:
    # Should the agent accept this unassigned task?
    def want_to_accept(self, view, task):
        return True

    # Should the agent give up this task, which is assigned to it?
    def do_not_want_to_accept(self, view, task):
        return False


# Accept every task the agent can do.  (TaskAgent; task_world_base and
# task_world_any.)
class AcceptAnyPolicy(AcceptancePolicy):
    pass


# Always accept tasks of the agent's own colour.  Accept a task of another
# colour only when there is no own-colour task available and the agent is
# not already committed to a task.  Never give up a task.
# (PriorityTaskAgent; task_world_priority.)
class PriorityPolicy(AcceptancePolicy):
    def want_to_accept(self, view, task):
        if task.colour == view.own_colour:
            return True
        return not view.own_colour_task_available() and not view.committed()


# Adds two rules on top of another policy:
#
# * Own colour: hold at most own_task_limit unfinished tasks of the agent's
#   own colour at once (including the one being worked on).  Beyond that the
#   agent considers itself overloaded and does not accept any more, so they
#   stay unclaimed and other agents can take them.  None means no limit.
#
# * Other colours: only accept a task of another colour once it has been
#   seen unclaimed for at least accept_lag cycles.  0 means no lag.
#
# The inner policy's own conditions still apply.
class LimitAndLagPolicy(AcceptancePolicy):
    def __init__(self, inner, own_task_limit=3, accept_lag=1):
        self.inner = inner
        self.own_task_limit = own_task_limit
        self.accept_lag = accept_lag
        self.first_seen_unclaimed = {}

    def want_to_accept(self, view, task):
        if task.colour == view.own_colour:
            if (self.own_task_limit is not None
                    and view.own_tasks_held() >= self.own_task_limit):
                view.log(f'{view.agent} is overloaded and leaves {task.name}')
                return False
            return self.inner.want_to_accept(view, task)
        # Another colour.  Always record when we first saw it unclaimed, so
        # the lag runs even while the inner policy would say no.  We are
        # only asked about unclaimed tasks, so the first time we are asked
        # is when we first saw it unclaimed.
        first = self.first_seen_unclaimed.setdefault(task.name, view.iteration)
        waited = view.iteration - first >= self.accept_lag
        return self.inner.want_to_accept(view, task) and waited

    def do_not_want_to_accept(self, view, task):
        return self.inner.do_not_want_to_accept(view, task)
