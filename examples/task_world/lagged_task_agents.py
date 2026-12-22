from base_task_agent import TaskAgent
from priority_task_agent import PriorityTaskAgent

# Acceptance rules added on top of an existing task agent:
#
# * Own colour: the agent holds at most OWN_TASK_LIMIT unfinished tasks of
#   its own colour at once (including the one it is working on).  Beyond
#   that it considers itself overloaded and does not accept any more, so
#   they stay unclaimed and other agents can take them.  If OWN_TASK_LIMIT
#   is None there is no limit: the agent accepts every task of its own
#   colour, however busy it is.
#
# * Other colours: the agent only accepts a task of another colour once it
#   has seen it unclaimed for at least ACCEPT_LAG cycles.  This gives the
#   task's owner the chance to claim it first, and avoids several agents
#   accepting the same new task in the same stage.  If ACCEPT_LAG is 0 there
#   is no lag.
#
# Any other conditions the underlying agent has for accepting a task still
# apply (e.g. a PriorityTaskAgent only helps when it has no own-colour work).
class LaggedAcceptance:
    OWN_TASK_LIMIT = 3
    ACCEPT_LAG = 1

    def want_to_accept(self, r_name):
        task = self.find_specific_task(r_name)
        if task is None:
            # Not an individual task (e.g. the colour_tasks responsibility).
            return super().want_to_accept(r_name)
        if task.getColour() == self.own_colour:
            if (self.OWN_TASK_LIMIT is not None
                    and self.own_tasks_held() >= self.OWN_TASK_LIMIT):
                self.print_level(f'{self.name} is overloaded and leaves {r_name}', 3)
                return False
            return super().want_to_accept(r_name)
        # Another colour.  Always record when we first saw it unclaimed, so
        # the lag runs even while the underlying agent would say no.
        waited = self.waited_long_enough(r_name)
        return super().want_to_accept(r_name) and waited

    # Unfinished tasks of our own colour assigned to us.
    def own_tasks_held(self):
        return sum(1 for r in self.specific_tasks()
                   if r.getColour() == self.own_colour
                   and self.name in r.assigned and not self.is_done(r.name))

    # want_to_accept is only asked about unclaimed tasks, so the first time
    # we are asked about a task is when we first saw it unclaimed.
    def waited_long_enough(self, r_name):
        if not hasattr(self, 'first_seen_unclaimed'):
            self.first_seen_unclaimed = {}
        first = self.first_seen_unclaimed.setdefault(r_name, self.world.iterations)
        return self.world.iterations - first >= self.ACCEPT_LAG


# A TaskAgent (no prioritisation) with lagged acceptance.
class LaggedTaskAgent(LaggedAcceptance, TaskAgent):
    pass


# A PriorityTaskAgent with lagged acceptance.
class LaggedPriorityTaskAgent(LaggedAcceptance, PriorityTaskAgent):
    pass


# As above, but with no limit on tasks of the agent's own colour: it accepts
# all of them, and never considers itself overloaded.  Only the lag on other
# colours applies.
class LaggedTaskAgentNoLimit(LaggedTaskAgent):
    OWN_TASK_LIMIT = None


class LaggedPriorityTaskAgentNoLimit(LaggedPriorityTaskAgent):
    OWN_TASK_LIMIT = None


# The three-task limit on the agent's own colour, but no lag on accepting
# tasks of other colours.
class LimitedTaskAgent(LaggedTaskAgent):
    ACCEPT_LAG = 0


class LimitedPriorityTaskAgent(LaggedPriorityTaskAgent):
    ACCEPT_LAG = 0
