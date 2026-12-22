# Task generation policies for task agents.
#
# In the theory, step three is T_1 = generate_tasks(B, R, A, C, H, T): the
# agent generates the tasks - actions - it will carry out this cycle.  For a
# task agent, a task is a step of work on one of its responsibilities; the
# task has the same name as the responsibility (and the world item) it works
# on, e.g. green_task_3.
#
# A task generation policy decides from an AgentView (see agent_view.py),
# returning the names of the tasks to carry out (possibly none).  The
# policies here work on one responsibility at a time and finish what they
# start: while the agent is working on an unfinished responsibility they keep
# working on it, and otherwise they pick one to start.

class TaskGenerationPolicy:
    def generate_tasks(self, view):
        return []


class FinishWhatYouStartPolicy(TaskGenerationPolicy):
    def generate_tasks(self, view):
        mine = view.my_responsibilities()
        target = view.working_on if view.working_on is not None else self.choose(view, mine)
        # Only work on it while it is one of our unfinished responsibilities.
        if target is not None and any(r.name == target for r in mine):
            return [target]
        return []

    # Which of the agent's unfinished responsibilities to start on next.
    def choose(self, view, mine):
        return None


# Start on the first of the agent's responsibilities, whatever its colour.
# (TaskAgent.)
class WorkOnFirstPolicy(FinishWhatYouStartPolicy):
    def choose(self, view, mine):
        return mine[0].name if mine else None


# Start on a responsibility of the agent's own colour if it has one,
# otherwise the first other one.  (PriorityTaskAgent.)
class WorkOnOwnColourFirstPolicy(FinishWhatYouStartPolicy):
    def choose(self, view, mine):
        for r in mine:
            if r.colour == view.own_colour:
                return r.name
        return mine[0].name if mine else None
