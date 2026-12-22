from responsibility_agent import Responsibility, Continuation, FakeLogicObject

# Responsibilities in the task world.
#
# The world contains items of work, named <colour>_task_<n> (e.g.
# green_task_3), which are done after enough work has been put into them.
# An agent's responsibilities are about getting these items done; the tasks
# it generates (see generate_tasks) are the actions it takes towards that.
#
# * ColourResponsibility(colour), named <colour>_tasks: being responsible
#   for every item of that colour.  It never succeeds or fails; whenever an
#   item of its colour is perceived it generates an ItemResponsibility for
#   it (its continuation).
# * ItemResponsibility(item, colour), named after the item: being
#   responsible for that one item being done.  It succeeds when the item is
#   done.

class ColourResponsibility(Responsibility):
    def __init__(self, colour):
        super().__init__(colour + "_tasks")
        self.colour = colour
        self.addContinuation(ItemContinuation())
        self.addAllSubFailures()
        self.agents = [colour]

        # faking this because we don't have sophisticated logical reasonnig
    def get_continuations(self, beliefs):
        output = super().get_continuations(beliefs)

        for c in self.continuations:
            if isinstance(c, ItemContinuation):
                for b in beliefs.beliefs:
                    if self.is_colour(b, self.colour):
                        for r in c.getItemContinuation(b, self.colour):
                            output.append(r)
        return output

    def is_colour(self, b, colour):
        if b.name.startswith(colour):
            return True
        else:
            return False

# Generates the responsibility for a perceived item.
class ItemContinuation(Continuation):
    def __init__(self):
        super().__init__()
        # Not that if all conditions hold then the continuation returns
        #self.addCondition(there is a green task)

    def getItemContinuation(self, b, colour):
                #print("generating new reponsibilty")
        r = ItemResponsibility(b.name, colour)
        return [r]


class ItemResponsibility(Responsibility):
    def __init__(self, item_name, colour):
        super().__init__(item_name)
        done = FakeLogicObject("done_" + item_name)
        self.addSuccess(done)
        self.colour = colour
        # need to figure out what the continuations are.

    def getColour(self):
        return self.colour
