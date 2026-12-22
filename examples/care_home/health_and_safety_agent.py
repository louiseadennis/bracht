from responsibility_agent import ResponsibilityAgent, FakeLogicObject, Broadcast, Delegate
from care_home_responsibilities import HealthAndSafety

class HealthAndSafetyAgent(ResponsibilityAgent):
    def __init__(self, env, name):
        super().__init__(name, env)
        self.addResponsibility(HealthAndSafety())
        self.dgc["clean_spill"] = ["cleaner1","cleaner2"]
        self.dgc["notify"] = ["cleaner1","cleaner2"]
        self.dgc["health_and_safety"] = ["coordinator"]
        self.dgc["ensure_no_spills"] = ["coordinator"]
        self.dgc["generate_report"] = ["coordinator"]
        self.hierarchy["coordinator"] = ["cleaner1","cleaner2"]
        self.delegated_1 = False
        for r in self.responsibilities:
            print("      " + r.name)

    # T_1: delegate cleaning the stairs spill to cleaner1 (once).  The
    # coordinator holds health_and_safety, so clean_spill is one of the
    # responsibilities it acts on even though it cannot clean itself.
    def generate_tasks(self):
        tasks = []
        for r in self.responsibilities_to_act_on():
            if (r.name == "clean_spill" and self.i_believe("spill_stairs") and not self.delegated_1):
                tasks.append(Broadcast(Delegate("coordinator", "clean_spill", "cleaner1")))
                self.delegated_1 = True
        return tasks
        
    def i_believe(self, string):
         if (self.beliefs.believes(FakeLogicObject(string))):
            return True
            
    def want_to_accept(self, r_name):
        return True
        
    def do_not_want_to_accept(self, r_name):
        return False
            
