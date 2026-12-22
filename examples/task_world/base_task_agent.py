from responsibility_agent import ResponsibilityAgent, FakeLogicObject
from task_world_responsibilities import Task, SpecificTask
from acceptance_policies import AcceptAnyPolicy, TaskInfo, TaskView

class TaskAgent(ResponsibilityAgent):
    # Which tasks the agent accepts and gives up is decided by its acceptance
    # policy (see acceptance_policies.py).  By default it accepts every task
    # it can do.
    def __init__(self, env, name, colour, policy=None):
        super().__init__(name, env)
        self.policy = policy if policy is not None else AcceptAnyPolicy()
        # self.colours lists every colour the agent can do (see add_colour);
        # own_colour is the one it was created with.
        self.colours = [colour]
        self.own_colour = colour
        self.addResponsibility(Task(colour))
        self.dgc[colour + "_tasks"] = [name]
        self.current_colour_tasks = []
        
    def generate_tasks(self, r):
        tasks = []
        if self.current_colour_tasks and self.beliefs.believes(FakeLogicObject("done_" + self.current_colour_tasks[0])):
            self.current_colour_tasks = []
        # don't think need to check colour - this will only generate tasks for responsibilities accepted
        #if isinstance(r, SpecificTask) and self.my_colour(r.getColour()) and not self.current_colour_tasks:
        #    self.current_colour_tasks = [r.name]
        if isinstance(r, SpecificTask) and not self.current_colour_tasks:
            self.current_colour_tasks = [r.name]
        if self.current_colour_tasks and self.current_colour_tasks[0] == r.name:
            tasks.append(FakeLogicObject(self.current_colour_tasks[0]))
        return tasks

    def getHighLevelResponsibilities(self):
        new_r = super().getHighLevelResponsibilities()
        for b in self.beliefs.beliefs:
            self.print_level(b)
        return new_r
            
    # The want_to_accept and do_not_want_to_accept hooks (see stage 1 of
    # ResponsibilityAgent.process_stage) are decided by the acceptance policy
    # for individual tasks.  Other responsibilities (e.g. colour_tasks) are
    # always accepted and never given up.
    def want_to_accept(self, r_name):
        view = self.task_view()
        task = view.find(r_name)
        if task is None:
            return True
        return self.policy.want_to_accept(view, task)

    def do_not_want_to_accept(self, r_name):
        view = self.task_view()
        task = view.find(r_name)
        if task is None:
            return False
        return self.policy.do_not_want_to_accept(view, task)

    # A plain description of what this agent knows, for its policy.
    def task_view(self):
        current = self.current_colour_tasks[0] if self.current_colour_tasks else None
        if current is not None and self.is_done(current):
            current = None
        return TaskView(
            agent=self.name,
            own_colour=self.own_colour,
            colours=tuple(self.colours),
            iteration=self.world.iterations,
            current_task=current,
            tasks=[TaskInfo(r.name, r.getColour(), tuple(r.assigned), self.is_done(r.name))
                   for r in self.specific_tasks()],
            log=lambda s: self.print_level(s, 3),
        )
        
    def update_dgc(self, percepts):
        for p in percepts:
            if self.my_colour_starts_with(p.name):
                if p.name in self.dgc:
                    if self.name in self.dgc[p.name]:
                        self.print_level("do nothing", 4)
                    else:
                        self.dgc[p.name].add(self.name)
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

    # All individual tasks this agent knows about.
    def specific_tasks(self):
        return [r for r in self.getAllResponsibilities() if isinstance(r, SpecificTask)]

    def find_specific_task(self, r_name):
        for r in self.specific_tasks():
            if r.name == r_name:
                return r
        return None

    def is_done(self, task_name):
        return self.beliefs.believes(FakeLogicObject("done_" + task_name))

        

