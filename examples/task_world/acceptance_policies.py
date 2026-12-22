# Acceptance policies for task agents.
#
# In the theory (see stage 1 of ResponsibilityAgent.process_stage):
#   Accepted    = {r | r \in U \land (self, r) \in C \land want_to_accept(r)}
#   NotAccepted = {r | (self, r) \in A_3 \land do_not_want_to_accept(r)}
# These are decisions about responsibilities, not tasks: whether to take on
# responsibility for an item of work, and whether to give one up.  A policy
# supplies want_to_accept and do_not_want_to_accept for the agent's
# ItemResponsibilities.  It decides only from an AgentView - a plain
# description of what the agent knows - so that a policy could equally be a
# hand-coded strategy or, later, a language model given the view as a
# prompt.

from agent_view import ResponsibilityInfo, AgentView


class AcceptancePolicy:
    # Should the agent accept this unassigned responsibility?
    def want_to_accept(self, view, responsibility):
        return True

    # Should the agent give up this responsibility, which is assigned to it?
    def do_not_want_to_accept(self, view, responsibility):
        return False


# Accept every responsibility the agent can take on.  (TaskAgent;
# task_world_base and task_world_any.)
class AcceptAnyPolicy(AcceptancePolicy):
    pass


# Always accept responsibilities of the agent's own colour.  Accept one of
# another colour only when there is no own-colour responsibility available
# and the agent is not already committed to one.  Never give one up.
# (PriorityTaskAgent; task_world_priority.)
class PriorityPolicy(AcceptancePolicy):
    def want_to_accept(self, view, responsibility):
        if responsibility.colour == view.own_colour:
            return True
        return not view.own_colour_responsibility_available() and not view.committed()


# Adds two rules on top of another policy:
#
# * Own colour: hold at most own_responsibility_limit unfinished
#   responsibilities of the agent's own colour at once (including the one
#   being worked on).  Beyond that the agent considers itself overloaded and
#   does not accept any more, so they stay unclaimed and other agents can
#   take them.  None means no limit.
#
# * Other colours: only accept a responsibility of another colour once it has
#   been seen unclaimed for at least accept_lag cycles.  0 means no lag.
#
# The inner policy's own conditions still apply.
class LimitAndLagPolicy(AcceptancePolicy):
    def __init__(self, inner, own_responsibility_limit=3, accept_lag=1):
        self.inner = inner
        self.own_responsibility_limit = own_responsibility_limit
        self.accept_lag = accept_lag
        self.first_seen_unclaimed = {}

    def want_to_accept(self, view, responsibility):
        if responsibility.colour == view.own_colour:
            if (self.own_responsibility_limit is not None
                    and view.own_responsibilities_held() >= self.own_responsibility_limit):
                view.log(f'{view.agent} is overloaded and leaves {responsibility.name}')
                return False
            return self.inner.want_to_accept(view, responsibility)
        # Another colour.  Always record when we first saw it unclaimed, so
        # the lag runs even while the inner policy would say no.  We are
        # only asked about unclaimed responsibilities, so the first time we
        # are asked is when we first saw it unclaimed.
        first = self.first_seen_unclaimed.setdefault(responsibility.name, view.iteration)
        waited = view.iteration - first >= self.accept_lag
        return self.inner.want_to_accept(view, responsibility) and waited

    def do_not_want_to_accept(self, view, responsibility):
        return self.inner.do_not_want_to_accept(view, responsibility)
