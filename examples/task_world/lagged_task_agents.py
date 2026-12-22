from base_task_agent import TaskAgent
from priority_task_agent import PriorityTaskAgent
from acceptance_policies import AcceptAnyPolicy, PriorityPolicy, LimitAndLagPolicy

# Task agents whose acceptance policy adds a limit on own-colour tasks and/or
# a lag on accepting other colours (see LimitAndLagPolicy in
# acceptance_policies.py):
#
# * OWN_TASK_LIMIT: hold at most this many unfinished tasks of the agent's
#   own colour, leaving further ones unclaimed.  None means no limit.
# * ACCEPT_LAG: only accept a task of another colour once it has been seen
#   unclaimed for this many cycles.  0 means no lag.
#
# The underlying agent's own acceptance conditions still apply (e.g. a
# PriorityTaskAgent only helps when it has no own-colour work).


# A TaskAgent (no prioritisation) with a limit and a lag.
class LaggedTaskAgent(TaskAgent):
    OWN_TASK_LIMIT = 3
    ACCEPT_LAG = 1

    def __init__(self, env, name, colour):
        super().__init__(env, name, colour, LimitAndLagPolicy(
            AcceptAnyPolicy(), self.OWN_TASK_LIMIT, self.ACCEPT_LAG))


# A PriorityTaskAgent with a limit and a lag.
class LaggedPriorityTaskAgent(PriorityTaskAgent):
    OWN_TASK_LIMIT = 3
    ACCEPT_LAG = 1

    def __init__(self, env, name, colour):
        super().__init__(env, name, colour, LimitAndLagPolicy(
            PriorityPolicy(), self.OWN_TASK_LIMIT, self.ACCEPT_LAG))


# Lag only: no limit on tasks of the agent's own colour.
class LaggedTaskAgentNoLimit(LaggedTaskAgent):
    OWN_TASK_LIMIT = None


class LaggedPriorityTaskAgentNoLimit(LaggedPriorityTaskAgent):
    OWN_TASK_LIMIT = None


# Limit only: no lag on accepting tasks of other colours.
class LimitedTaskAgent(LaggedTaskAgent):
    ACCEPT_LAG = 0


class LimitedPriorityTaskAgent(LaggedPriorityTaskAgent):
    ACCEPT_LAG = 0
