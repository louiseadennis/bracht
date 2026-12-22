from responsibility_agent import FakeLogicObject
from task_world_responsibilities import Task, SpecificTask
from base_task_agent import TaskAgent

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
class PriorityTaskAgent(TaskAgent):
    def __init__(self, env, name, colour):
        super().__init__(env, name, colour)
        # self.colours lists every colour the agent can do; this is the one
        # it prefers.
        self.own_colour = colour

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

    def want_to_accept(self, r_name):
        task = self.find_specific_task(r_name)
        if task is None:
            # Not an individual task (e.g. the colour_tasks responsibility).
            return True
        if task.getColour() == self.own_colour:
            return True
        # Another colour: only if there is nothing of our own colour to do
        # and we are not already committed to some other task.
        return not self.own_colour_task_available() and not self.committed()

    # Keep what has been accepted: the agent finishes what it starts.
    def do_not_want_to_accept(self, r_name):
        return False

    # Is there a task of our own colour that we could work on: not done, and
    # either unassigned or assigned to us?
    def own_colour_task_available(self):
        for r in self.specific_tasks():
            if (r.getColour() == self.own_colour and not self.is_done(r.name)
                    and (not r.assigned or self.name in r.assigned)):
                return True
        return False

    # Are we currently working on, or assigned to, a task that is not done?
    def committed(self):
        if self.current_colour_tasks and not self.is_done(self.current_colour_tasks[0]):
            return True
        for r in self.specific_tasks():
            if self.name in r.assigned and not self.is_done(r.name):
                return True
        return False

    def specific_tasks(self):
        return [r for r in self.getAllResponsibilities() if isinstance(r, SpecificTask)]

    def find_specific_task(self, r_name):
        for r in self.specific_tasks():
            if r.name == r_name:
                return r
        return None

    def is_done(self, task_name):
        return self.beliefs.believes(FakeLogicObject("done_" + task_name))
