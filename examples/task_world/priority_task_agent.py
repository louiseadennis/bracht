from responsibility_agent import FakeLogicObject
from task_world_responsibilities import Task, SpecificTask
from base_task_agent import TaskAgent
from acceptance_policies import PriorityPolicy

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
# committed to another task.  That acceptance rule is PriorityPolicy (see
# acceptance_policies.py); choosing which accepted task to work on is below.
class PriorityTaskAgent(TaskAgent):
    def __init__(self, env, name, colour, policy=None):
        super().__init__(env, name, colour,
                         policy if policy is not None else PriorityPolicy())

    def generate_tasks(self, r):
        tasks = []
        if self.current_colour_tasks and self.is_done(self.current_colour_tasks[0]):
            self.current_colour_tasks = []
        if not self.current_colour_tasks:
            chosen = self.choose_task()
            if chosen:
                self.current_colour_tasks = [chosen.name]
        if self.current_colour_tasks and self.current_colour_tasks[0] == r.name:
            tasks.append(FakeLogicObject(self.current_colour_tasks[0]))
        return tasks

    # Pick the next task to work on from those assigned to this agent:
    # one of its own colour if there is one, otherwise any other.
    def choose_task(self):
        mine = [r for r in self.specific_tasks()
                if self.name in r.assigned and not self.is_done(r.name)]
        for r in mine:
            if r.getColour() == self.own_colour:
                return r
        if mine:
            return mine[0]
        return None
