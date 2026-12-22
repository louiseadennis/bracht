from responsibility_agent import ResponsibilityAgent, FakeLogicObject
from task_world_responsibilities import ColourResponsibility, ItemResponsibility
from agent_view import ResponsibilityInfo, AgentView
from acceptance_policies import AcceptAnyPolicy
from task_generation_policies import WorkOnFirstPolicy

class TaskAgent(ResponsibilityAgent):
    # Two policies make this agent's decisions, each from an AgentView:
    # * its acceptance policy (acceptance_policies.py) decides which
    #   responsibilities it accepts and gives up - by default every one it
    #   can take on;
    # * its task generation policy (task_generation_policies.py) decides
    #   which tasks it carries out each cycle - by default steps of work on
    #   its first responsibility, until that is done.
    def __init__(self, env, name, colour, acceptance_policy=None, task_policy=None):
        super().__init__(name, env)
        self.acceptance_policy = acceptance_policy if acceptance_policy is not None else AcceptAnyPolicy()
        self.task_policy = task_policy if task_policy is not None else WorkOnFirstPolicy()
        # self.colours lists every colour the agent can do (see add_colour);
        # own_colour is the one it was created with.
        self.colours = [colour]
        self.own_colour = colour
        self.addResponsibility(ColourResponsibility(colour))
        self.dgc[colour + "_tasks"] = [name]
        # The responsibility the agent is working on, kept between cycles.
        self.working_on = None
        
    # T_1 = generate_tasks(B, R, A, C, H, T), decided by the task generation
    # policy.  Each task is a step of work on a responsibility and has the
    # same name, so the task tells us which responsibility we are working on.
    def generate_tasks(self):
        view = self.agent_view()
        tasks = self.task_policy.generate_tasks(view)
        if tasks:
            self.working_on = tasks[0]
        elif view.working_on is None:
            self.working_on = None
        return [FakeLogicObject(t) for t in tasks]

    def getHighLevelResponsibilities(self):
        new_r = super().getHighLevelResponsibilities()
        for b in self.beliefs.beliefs:
            self.print_level(b)
        return new_r
            
    # The want_to_accept and do_not_want_to_accept hooks (see stage 1 of
    # ResponsibilityAgent.process_stage) are decided by the acceptance policy
    # for the agent's ItemResponsibilities.  Other responsibilities (its
    # ColourResponsibility, e.g. green_tasks) are always accepted and never
    # given up.
    def want_to_accept(self, r_name):
        view = self.agent_view()
        responsibility = view.find(r_name)
        if responsibility is None:
            return True
        return self.acceptance_policy.want_to_accept(view, responsibility)

    def do_not_want_to_accept(self, r_name):
        view = self.agent_view()
        responsibility = view.find(r_name)
        if responsibility is None:
            return False
        return self.acceptance_policy.do_not_want_to_accept(view, responsibility)

    # A plain description of what this agent knows, for its policies.
    def agent_view(self):
        working_on = self.working_on
        if working_on is not None and self.is_done(working_on):
            working_on = None
        return AgentView(
            agent=self.name,
            own_colour=self.own_colour,
            colours=tuple(self.colours),
            iteration=self.world.iterations,
            working_on=working_on,
            responsibilities=[ResponsibilityInfo(r.name, r.getColour(), tuple(r.assigned),
                                                 self.is_done(r.name))
                              for r in self.item_responsibilities()],
            log=lambda s: self.print_level(s, 3),
        )
        
    def update_dgc(self, percepts):
        for p in percepts:
            if self.my_colour_starts_with(p.name):
                if p.name in self.dgc:
                    if self.name in self.dgc[p.name]:
                        self.print_level("do nothing", 4)
                    else:
                        self.dgc[p.name].append(self.name)
                else:
                    self.dgc[p.name] = [self.name]
                    
    def my_colour_starts_with(self, string):
        for colour in self.colours:
            if string.startswith(colour):
                return True
        return False
                    
    def my_colour(self, string):
        for colour in self.colours:
            if string == colour:
                return True
        return False
        
    def add_dgc(self, colour):
        self.dgc[colour + "_tasks"] = [self.name]
        
    def add_colour(self, colour):
        self.colours.append(colour)

    # The agent's responsibilities for individual items of work.
    def item_responsibilities(self):
        return [r for r in self.getAllResponsibilities() if isinstance(r, ItemResponsibility)]

    # Is the item this responsibility is about done?
    def is_done(self, item_name):
        return self.beliefs.believes(FakeLogicObject("done_" + item_name))
