from responsibility_agent import ResponsibilityAgent, FakeLogicObject
from task_world_responsibilities import Task, SpecificTask
from task_view import TaskInfo, TaskView
from acceptance_policies import AcceptAnyPolicy
from task_choice_policies import FirstTaskPolicy

class TaskAgent(ResponsibilityAgent):
    # Two policies make this agent's decisions, each from a TaskView:
    # * its acceptance policy (acceptance_policies.py) decides which tasks it
    #   accepts and gives up - by default every task it can do;
    # * its task choice policy (task_choice_policies.py) decides which of its
    #   tasks it works on next - by default the first one.
    def __init__(self, env, name, colour, acceptance_policy=None, choice_policy=None):
        super().__init__(name, env)
        self.acceptance_policy = acceptance_policy if acceptance_policy is not None else AcceptAnyPolicy()
        self.choice_policy = choice_policy if choice_policy is not None else FirstTaskPolicy()
        # self.colours lists every colour the agent can do (see add_colour);
        # own_colour is the one it was created with.
        self.colours = [colour]
        self.own_colour = colour
        self.addResponsibility(Task(colour))
        self.dgc[colour + "_tasks"] = [name]
        self.current_colour_tasks = []
        
    # T_1 = generate_tasks(B, R, A, C, H, T): work on one task.  The agent
    # finishes what it starts; when it has no unfinished task, its task choice
    # policy picks the next one.  current_colour_tasks records the task being
    # worked on between cycles.
    def generate_tasks(self):
        view = self.task_view()
        if view.current_task is None:
            chosen = self.choice_policy.choose_task(view)
            self.current_colour_tasks = [chosen] if chosen else []
        if not self.current_colour_tasks:
            return []
        current = self.current_colour_tasks[0]
        # Only work on it while it is one of our responsibilities.
        if any(r.name == current for r in self.responsibilities_to_act_on()):
            return [FakeLogicObject(current)]
        return []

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
        return self.acceptance_policy.want_to_accept(view, task)

    def do_not_want_to_accept(self, r_name):
        view = self.task_view()
        task = view.find(r_name)
        if task is None:
            return False
        return self.acceptance_policy.do_not_want_to_accept(view, task)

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

        

