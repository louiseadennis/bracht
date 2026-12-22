# Task choice policies for task agents.
#
# In the theory, step three is T_1 = generate_tasks(B, R, A, C, H, T).  For a
# task agent, the decision inside generate_tasks is which of the tasks it is
# assigned to work on next.  A task choice policy makes that decision from a
# TaskView (see task_view.py), returning the name of a task, or None to do
# nothing.  It is only asked when the agent is not already working on an
# unfinished task: agents finish what they start.

class TaskChoicePolicy:
    def choose_task(self, view):
        return None


# Work on the first unfinished task assigned to the agent, whatever its
# colour.  (TaskAgent.)
class FirstTaskPolicy(TaskChoicePolicy):
    def choose_task(self, view):
        mine = view.mine()
        return mine[0].name if mine else None


# Work on an unfinished task of the agent's own colour if it is assigned one,
# otherwise the first other task assigned to it.  (PriorityTaskAgent.)
class OwnColourFirstPolicy(TaskChoicePolicy):
    def choose_task(self, view):
        mine = view.mine()
        for t in mine:
            if t.colour == view.own_colour:
                return t.name
        return mine[0].name if mine else None
