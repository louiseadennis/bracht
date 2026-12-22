from responsibility_agent import ResponsibilityAgent, FakeLogicObject
from care_home_responsibilities import CleanSpill, CleanSpillNoDefault

# NB.  In some worlds the cleaners are cleaner1 and cleaner2 and some they are called cleanerA and cleanerB - at the moment this seems to work but is obviously messy.
class CleaningAgent(ResponsibilityAgent):
    def __init__(self, env, name):
        super().__init__(name, env)
        self.addResponsibility(CleanSpill())
        self.dgc["clean_spill"] = ["cleaner1","cleaner2","cleaner_spare"]
        self.dgc["notify"] = ["cleaner1","cleaner2"]
        self.hierarchy["coordinator"] = ["cleaner1","cleaner2"]
        
    # T_1: for each responsibility this agent is assigned (and their
    # sub-responsibilities), decide what, if anything, to do about it.
    def generate_tasks(self):
        tasks = []
        for r in self.responsibilities_to_act_on():
            tasks = tasks + self.tasks_for_responsibility(r)
        return tasks

    def tasks_for_responsibility(self, r):
        tasks = []
        need_to_clean = (r.name == "clean_spill" or r.name == "clean_spill_no_defaults")
        if (r.name == "notify"):
            tasks.append(FakeLogicObject("notify"))
        elif (need_to_clean and self.i_believe("spill")):
            tasks.append(FakeLogicObject("clean"))
        elif (need_to_clean and self.i_believe("spill_stairs") and self.name == "cleaner1" and self.i_believe("at_stairs_cleaner_1")):
            tasks.append(FakeLogicObject("clean"))
        elif (need_to_clean and self.i_believe("spill_stairs") and self.name == "cleaner1" and not "cleaner2" in r.assigned and not self.i_believe("broken_cleaner_1")):
            tasks.append(FakeLogicObject("move_stairs"))
        elif (need_to_clean and self.i_believe("spill_stairs") and (self.name == "cleaner2" or self.name == "cleaner_spare") and self.i_believe("at_stairs_cleaner_2")):
            tasks.append(FakeLogicObject("clean"))
        elif (need_to_clean and self.i_believe("spill_stairs") and (self.name == "cleaner2" or self.name == "cleaner_spare") and not "cleaner1" in r.assigned):
            tasks.append(FakeLogicObject("move_stairs"))
        elif (need_to_clean and self.i_believe("spill_hall") and self.name == "cleaner1" and self.i_believe("at_hall_cleaner_1")):
            tasks.append(FakeLogicObject("clean"))
        elif (need_to_clean and self.i_believe("spill_hall") and (self.name == "cleaner2" or self.name == "cleaner_spare") and self.i_believe("at_stairs_cleaner_2")):
            tasks.append(FakeLogicObject("clean"))
        elif (need_to_clean and self.i_believe("spill_stairs") and self.nearest_to("stairs")) and (self.name == "cleaner2" or self.name == "cleaner_spare" or not self.i_believe("broken_cleaner_1")):
            tasks.append(FakeLogicObject("move_stairs"))
        elif (need_to_clean and self.i_believe("spill_hall") and self.nearest_to("hall")):
            tasks.append(FakeLogicObject("move_hall"))
        return tasks
        
    def i_believe(self, string):
         if (self.beliefs.believes(FakeLogicObject(string))):
            return True
            
    def want_to_accept(self, r_name):
        return True
        
    def do_not_want_to_accept(self, r_name):
        return False
            
    def update_dgc(self, percepts):
        #self.print_dgc()
        if (FakeLogicObject("broken_cleaner_1") in percepts and self.name == "cleaner1"):
            print("UPDATING")
            new_dgc = []
            for c in self.dgc.get("clean_spill"):
                if (c != "cleaner1"):
                    new_dgc.append(c)
            self.dgc["clean_spill"] = new_dgc
        self.print_dgc()
        
    def nearest_to(self, location):
        if (location == "stairs"):
            if (self.name == "cleaner1"):
                if (self.i_believe("at_stairs_cleaner_1")):
                    return True
                elif (self.i_believe("near_stairs_cleaner_1") and not self.i_believe("at_stairs_cleaner_2")):
                    return True
                elif (self.i_believe("middle_cleaner_1") and not self.i_believe("at_stairs_cleaner_2") and not self.i_believe("near_stairs_cleaner_2")):
                    return True
                elif (self.i_believe("near_hall_cleaner_1") and (self.i_believe("near_hall_cleaner_2") or self.i_believe("at_hall_cleaner_2"))):
                    return True
                elif (self.i_believe("at_hall_cleaner_1") and self.i_believe("at_hall_cleaner_2")):
                    return True
                else:
                    return False
            else:
                if (self.i_believe("at_stairs_cleaner_2")):
                    return True
                elif (self.i_believe("near_stairs_cleaner_2") and not self.i_believe("at_stairs_cleaner_1")):
                    return True
                elif (self.i_believe("middle_cleaner_2") and not self.i_believe("at_stairs_cleaner_1") and not self.i_believe("near_stairs_cleaner_1")):
                    return True
                elif (self.i_believe("near_hall_cleaner_2") and (self.i_believe("near_hall_cleaner_1") or self.i_believe("at_hall_cleaner_1"))):
                    return True
                elif (self.i_believe("at_hall_cleaner_2") and self.i_believe("at_hall_cleaner_1")):
                    return True
                else:
                    return False
        else:
            if (self.name == "cleaner1"):
                if (self.i_believe("at_hall_cleaner_1")):
                    return True
                elif (self.i_believe("near_hall_cleaner_1") and not self.i_believe("at_hall_cleaner_2")):
                    return True
                elif (self.i_believe("middle_cleaner_1") and not self.i_believe("at_hall_cleaner_2") and not self.i_believe("near_hall_cleaner_2")):
                    return True
                elif (self.i_believe("near_stairs_cleaner_1") and (self.i_believe("near_stairs_cleaner_2") or self.i_believe("at_stairs_cleaner_2"))):
                    return True
                elif (self.i_believe("at_stairs_cleaner_1") and self.i_believe("at_stairs_cleaner_2")):
                    return True
                else:
                    return False
            else:
                if (self.i_believe("at_hall_cleaner_2")):
                    return True
                elif (self.i_believe("near_hall_cleaner_2") and not self.i_believe("at_hall_cleaner_1")):
                    return True
                elif (self.i_believe("middle_cleaner_2") and not self.i_believe("at_hall_cleaner_1") and not self.i_believe("near_hall_cleaner_1")):
                    return True
                elif (self.i_believe("near_stairs_cleaner_2") and (self.i_believe("near_stairs_cleaner_1") or self.i_believe("at_stairs_cleaner_1"))):
                    return True
                elif (self.i_believe("at_stairs_cleaner_2") and self.i_believe("at_stairs_cleaner_1")):
                    return True
                else:
                    return False
                    
# Happy Cleaning Agents are happy to accept responsibility
class HappyCleaningAgent(CleaningAgent):
    def __init__(self, env, name):
        super().__init__(env, name)
        self.removeResponsibility("clean_spill")
        print(self.responsibilities)
        self.addResponsibility(CleanSpillNoDefault())
 
# Grumpy Cleaning Agents don't accept responsibility for things unless forced upon them
class GrumpyCleaningAgent(CleaningAgent):
    def __init__(self, env, name):
        super().__init__(env, name)
        self.removeResponsibility("clean_spill")
        print(self.responsibilities)
        self.addResponsibility(CleanSpillNoDefault())
        
    def want_to_accept(self, r_name):
        print(self.name + " won't accept " + r_name)
        return False

# Angry Cleaning Agents don't accept responsibility come what may
class AngryCleaningAgent(CleaningAgent):
    def __init__(self, env, name):
        super().__init__(env, name)
                #self.removeResponsibility("clean_spill")
        print(self.responsibilities)
        #self.addResponsibility(CleanSpillNoDefault())
        
    def want_to_accept(self, r_name):
        print(self.name + " won't accept " + r_name)
        return False

    def do_not_want_to_accept(self, r_name):
        print(self.name + " rejects " + r_name)
        return True

# Put Upon Cleaning Agents don't only accept responsibility if no one else has
class PutUponCleaningAgent(CleaningAgent):
    def __init__(self, env, name):
        super().__init__(env, name)
        self.removeResponsibility("clean_spill")
        print(self.responsibilities)
        self.addResponsibility(CleanSpillNoDefault())
        self.unassigned_count_cleaning = 0
        
    def want_to_accept(self, r_name):
        if self.unassigned_count_cleaning < 1:
            print(self.name + " won't accept " + r_name)
            self.unassigned_count_cleaning = self.unassigned_count_cleaning + 1
            return False
        else:
            return True

