import copy

class ResponsibilityAgent:
    def __init__(self, n, env):
        self.name = n
        self.beliefs = BeliefBase()
        self.responsibilities = []
        self.hierarchy = {} # agents as keys, delegees as values
        self.dgc = {}  # responsibilities as keys, list of agents with dgc as values
        self.tasks = []
        self.world = env
        self.output_level = 5
        
    def process_stage(self, stage):
        self.print_level(f'\n{self.name} processing... ')
        if (stage == 0):
        # At the start of step one the agent state is <B, R, A, C, H, T>.
        # At this point in the cycle T should be the empty set.
        # The agent needs to understand which responsibilities have succeeded or failed this depends upon its success and failure conditions - these may refer to its sub-responsibilities (e.g., a responsibility may fail if any sub-responsibility fails or if all sub-responsibilities fail and so on, depending upon the responsibility).
        # Let OR be the set of responsibilities that have succeeded or failed:
        # OR = {r | r \in R \land  r = <name, Sub, SC, FC, Cont, N> \land (B |= SC \or B |= FC)}
        # We then generate new responsibilities from the continuation:
        # NR = {r | \exists res \in OR.  res = <name, Sub, SC, FC, Cont, N> \land exists <C, R> \in Cont.  B |= C \land r \in R}
        # After Step 1 the responsibility model <B, R, A, C, H, T> becomes <B, R  \cup NR/OR, A, C, H, T>
        # Note: There may be responsibilities that never succeed or fail because they always hold - e.g., health and safety.

            old_r = self.getHighLevelResponsibilities()
            new_r = [r for r in old_r if not r.succeed_or_fail(self.beliefs)]
            # At this point new_r is R/OR

            # Names already in use by responsibilities that are still live
            # (including their sub-responsibilities).  A continuation is only
            # added if it is not already one of these.  Responsibilities that
            # have just succeeded or failed (OR) are deliberately not included:
            # a continuation that replaces one of them with a fresh copy (e.g.
            # clean_spill succeeding and generating a new clean_spill) must be
            # kept, otherwise the responsibility silently disappears.
            live_names = set()
            for r in new_r:
                live_names.add(r.name)
                for sr in r.getSubResponsibilities():
                    live_names.add(sr.name)

            # Note this is a change from the theory in the word doc to avoid proliferation of responsibilities - this because health and safety has no clear success condition
            # BUT I don't want just continuations for those who have succeeded or failed
            # if r.succeed_or_fail(self.beliefs):
            for r in old_r:
                for res in r.get_continuations(self.beliefs):
                    if res.name not in live_names:
                        new_r.append(res)
                        live_names.add(res.name)

            # new_r should now be R/OR \cup NR
            self.responsibilities = new_r
            self.agents = self.world.agent_names()
        elif (stage == 1):
        
        # At the start of step two the agent state is <B, R, A, C, H, T>. T is the empty set.
        # In this stage the agent reasons about who has accepted each responsibility.   We treat A as a mapping from responsibilities to the set of the agents who are responsible for that responsibility.
        # We may have received messages from other agents (stored in our beliefs) about which responsibilities they have accepted, which they have delegated, any responsibilities they do not have dispositional guidance control for and so on.   These messages have been used to update the agent's beliefs, C mapping and so on (see Step 5).
        # Definition.  Given a responsibility model, RM = <B, R, A, C, H, T>  the default assignment of a responsibility in RM is
        # default_assignment(<name, Sub, SC, FC, Contl, N>) = {a | a \in N(B) \land (a, r) \in C})
        # The default assignment for a responsibility is the set of agents dictated by the norms associated with the responsibility unless we believe they do not have dispositional guidance control for that responsibility.  Note that N is a function from the beliefs to a set of agents.  This allows us to model, for instance, that the agent who finds a hazard is responsible for handling that hazard.
        # We update our assignment set with the default assignments:
        # Let A_1 be such that
        # A_1 = A \cup \{(r, a) | r \in R \land a \in default_assignment(r)\}

        # Then we update everything based on accept, not accept and delegate messages.
        # Let A_2 be such that
        # A_2 = A_1 \cup \{(r, a) | r \in R \land ( B |-accepts(a, r) \lor \exists a_1. (B |- delegate(r, a_1, a) \land (a_1, a) \in H) )\} / \{(a, r) | r \in R \land B |- not accepts(a, r)\}
        # Note that we allow agents to accept responsibilities even if we do not believe they have dispositional guidance control (this essentially means an agent trusts another agent's own knowledge of its capabilities to be more up-to-date/accurate.)
        # This means A_2(r) includes all agents who have explicitly accepted the responsibility, agents who have been delegated by the responsibility by someone this agent thinks has the right to do so and excludes all agents who have explicitly not accepted the responsibility and any agents who the agent previously thought were assigned the responsibility (if they have not signalled either way that they have accepted or rejected it - i.e., because it was assigned to them by the default norm or delegated to them by an authority agent).

        # Let
        # U = {r | A_2(r) = \emptyset}
        # U is the set of currently unassigned responsibilities after considering what all other agents have told us and the norms.
        # The agent must now consider whether it can accept responsibility for any of these unassigned responsibilities.
        # Let Accepted = {r | r \in U \land (self, r) \in C \land want_to_accept(r)}
        # A_3 = A_2 \cup \{(self, r) | r \in Accepted\}
        # want_to_accept is the agent's own choice about whether to take on a
        # responsibility it could do; the want_to_accept hook below implements it.
        #
        # The agent may also decline responsibilities assigned to it, whether by
        # default, delegation or its own acceptance:
        # Let NotAccepted = {r | (self, r) \in A_3 \land do_not_want_to_accept(r)}
        # A_4 = A_3 / \{(self, r) | r \in NotAccepted\}
        # The do_not_want_to_accept hook below implements this; the agent
        # broadcasts not_accept(self, r) for each r in NotAccepted.

        # Lastly the agent assigns to itself the tasks to broadcast which responsibilities it has accepted (or not accepted?)
        # BT = \{broadcast(accept(self, r)) | r \in R \land self \in A_4(r) \}
        # After Step 2 the responsibility model <B, R, A, C, H, T> becomes <B, R, A_4, C, H, T \cup BT>

            for r in self.getAllResponsibilities():
                self.print_level(self.name + " considering assigning " + r.name)
                if (not r.assigned):
                    for a in r.default_agents(self.beliefs):
                        # Only a default if we believe the agent has dgc for it;
                        # no dgc entry means no default agents.
                        if (a in self.dgc.get(r.name, []) and a in self.agents):
                            self.print_level(a + " gets " + r.name + " by default", 4)
                            r.assigned.append(a)
                    # r is in A_1 above
                # Iterate over a copy since we remove from r.assigned
                for a in list(r.assigned):
                    if (a in self.agents and self.dgc.get(r.name) and not a in self.dgc.get(r.name)):
                        self.print_level(a + " can't manage it", 4)
                        r.assigned.remove(a)
                    
                for a in self.beliefs.accept(r):
                    if (not a in r.assigned):
                        r.assigned.append(a)
                for a in self.beliefs.delegated_to(r, self.hierarchy):
                    self.print_level(a + " in delegates for " + r.name, 4)
                    if (a in self.agents and not a in r.assigned):
                        self.print_level(a + " has been delegated " + r.name,4)
                        r.assigned.append(a)
                for a in self.beliefs.not_accept(r):
                     if a in r.assigned:
                        r.assigned.remove(a)
                # for these three r was in A_2 above
                
                if (not r.assigned):
                    self.print_level(f'{r.name} not assigned')
                    # r was in U
                    if (self.dgc.get(r.name) and self.name in self.dgc.get(r.name)):
                        self.print_level(f'{self.name} considering {r.name}', 3)
                        if self.want_to_accept(r.name):
                            # r is in Accepted, so (self, r) is in A_3 above
                            r.assigned.append(self.name)
                            self.tasks.append(Broadcast(Accept(self.name, r.name)))
                 
                #print(r.assigned)
                # r is in NotAccepted above; removing self gives A_4
                if self.name in r.assigned and self.do_not_want_to_accept(r.name):
                        self.print_level(f'{r.name} rejected', 3)
                        r.assigned.remove(self.name)
                        self.tasks.append(Broadcast(Not_Accept(self.name, r.name)))
                   
                #Lastly - for convenience assign all sub-responsibilities
                for a in r.assigned:
                    self.print_level(f'{a}: checking for sub responsibilities', 3)
                    for rsub in r.getSubResponsibilities():
                        if not a in rsub.assigned:
                            rsub.assigned.append(a)
        elif (stage == 2):
        # At the start of step three the agent state is <B, R, A, C, H, T>, where T
        # holds the broadcasts generated in step two.
        # We assume the agent has some internal mechanism generate_tasks, so let
        # T_1 = generate_tasks(B, R, A, C, H, T)
        # These include delegation messages of the form delegate(r, a, d), meaning
        # a (this agent) delegates responsibility r to agent d.
        # Invalid delegations are then removed (if generate_tasks is correctly
        # implemented they should always be valid), and a final task is added to
        # broadcast the agent's state.

            # generate_tasks reads B, R, A, C, H and T from the agent itself
            # (self.beliefs, self.responsibilities and their assignments,
            # self.dgc, self.hierarchy and self.tasks) and returns T_1.
            self.tasks = self.tasks + self.generate_tasks()

            # Check delegations are ones this agent is entitled to make, and
            # drop any that are not so they are never broadcast.
            invalid_tasks = []
            for t in self.tasks:
                if t.name == "broadcast" and t.message.name == "delegate":
                    delegee = t.message.minion
                    responsibility = t.message.responsibility
                    delegated = [r for r in self.getAllResponsibilities()
                                 if r.name == responsibility]
                    if (t.message.boss != self.name
                            or not delegated
                            or delegee not in self.agents
                            or delegee not in self.hierarchy.get(self.name, [])
                            or delegee not in self.dgc.get(responsibility, [])):
                        self.print_level(f'{self.name} cannot make delegation {t.message.toString()}', 3)
                        invalid_tasks.append(t)
                    else:
                        for r in delegated:
                            if delegee not in r.assigned:
                                r.assigned.append(delegee)
            self.tasks = [t for t in self.tasks if t not in invalid_tasks]

            self.tasks.append(Broadcast(State(self.name, copy.deepcopy(self.responsibilities), copy.deepcopy(self.dgc))))
        elif (stage == 3):
            for task in self.tasks:
                self.world.do(self, task)
            self.tasks = []
        elif (stage == 4):
            percepts = self.world.get_percepts(self)
            messages = self.world.get_messages(self)
            
            for belief in percepts:
                if (not self.beliefs.believes(belief)):
                    self.beliefs.add(belief)
                    
            # Drop beliefs that are no longer perceived.  Build a new list
            # rather than removing while iterating, which skips items.
            percept_names = [b.name for b in percepts]
            self.beliefs.beliefs = [belief for belief in self.beliefs.beliefs
                                    if belief.name in percept_names]
            
            for message in messages:
                if (message.name == "accept"):
                    self.beliefs.add(message)
                    if (self.beliefs.not_accepted.get(message.responsibility) and message.agent in self.beliefs.not_accepted[message.responsibility]):
                        self.beliefs.not_accepted[message.responsibility].remove(message.agent)
                if (message.name == "not_accept"):
                    self.beliefs.add(message)
                    if (self.beliefs.accepted.get(message.responsibility) and message.agent in self.beliefs.accepted[message.responsibility]):
                        self.beliefs.accepted[message.responsibility].remove(message.agent)
                if (message.name == "delegate"):
                    self.beliefs.add(message)
                if (message.name == "state"):
                    for r in message.rs:
                        if not r in self.responsibilities:
                            self.responsibilities.append(r)
                    # The sender's dgc tells us what it believes it can do.
                    for c, capable in message.cap.items():
                        if message.agent in capable:
                            known = self.dgc.setdefault(c, [])
                            if message.agent not in known:
                                known.append(message.agent)
                                self.print_level(self.name + " thinks " + message.agent + " can do " + c, 4)
                    # If the sender has an entry for c that leaves itself out,
                    # it can't do c.  If it has no entry for c at all, it has
                    # told us nothing about c, so we leave our belief alone.
                    for c, capable in self.dgc.items():
                        if (message.agent in capable and c in message.cap
                                and message.agent not in message.cap[c]):
                            capable.remove(message.agent)
                            self.print_level(self.name + " thinks " + message.agent + " can't do " + c, 4)
                        
                                
                            
            self.update_dgc(percepts)
            
    # The agent's internal mechanism for generating tasks (step three):
    # T_1 = generate_tasks(B, R, A, C, H, T).  Agents override this; it reads
    # the agent's state and returns a list of new tasks.  It should not add
    # to self.tasks itself.  By default an agent generates no tasks.
    def generate_tasks(self):
        return []

    # A convenience for generate_tasks: the responsibilities this agent is
    # assigned, and every sub-responsibility of those (even ones this agent
    # is not assigned itself - e.g. so that it can delegate them), each once.
    def responsibilities_to_act_on(self):
        to_act_on = []
        for r in self.getAllResponsibilities():
            if self.name in r.assigned:
                for candidate in [r] + r.getSubResponsibilities():
                    if not any(candidate is c for c in to_act_on):
                        to_act_on.append(candidate)
        return to_act_on

    # this needs to be overriden by agents - its an internal process
    def update_dgc(self, percepts):
        return

    # Can be overridden by agents that may reject responsibilities
    # assigned to them.  By default an agent keeps what it is assigned.
    def do_not_want_to_accept(self, r_name):
        return False
                            
    def addResponsibility(self, r):
        self.responsibilities.append(r)
        
    def removeResponsibility(self, name):
        self.responsibilities = [r for r in self.responsibilities if r.name != name]
        
    def getHighLevelResponsibilities(self):
        responsibilities = []
        for r in self.responsibilities:
            responsibilities.append(r)
        return responsibilities

        
    def getAllResponsibilities(self):
        responsibilities = []
        for r in self.responsibilities:
            responsibilities.append(r)
            for sr in r.getSubResponsibilities():
                responsibilities.append(sr)
        return responsibilities
        
    def print_agent(self, stage, output_level):
        if (stage != 3):
            self.print_level(self.name)
        if (stage == 1 or stage == 4):
            self.print_beliefs()
        if (stage == 0 or stage == 4):
            self.print_responsibilities()
        if (stage == 1):
            self.print_assignments()
            self.print_dgc()
        # print("Capabilities:")
        # for x in self.dgc.keys():
        #    print(x + " :: " + str(self.dgc.get(x)))
        # print("Hierarchy:")
        # print(self.hierarchy)
        if (stage == 1 or stage == 2):
            self.print_tasks()
       
    def print_responsibilities(self):
        self.print_level("   Responsibilities in System:")
        for r in self.responsibilities:
            r.print_concise("      ", self.output_level)
            
    def print_beliefs(self):
        self.print_level("   Beliefs:")
        self.beliefs.print("      ", self.output_level)
        
    def print_assignments(self):
        self.print_level("   Assignments:")
        for r in self.responsibilities:
            self.print_level("      " + r.name + " :: " + str(r.assigned))
            
    def print_dgc(self):
        self.print_level("   DGC:")
        for r in self.dgc.keys():
            self.print_level("      " + r + " :: " + str(self.dgc.get(r)))
            
    def print_tasks(self):
        self.print_level("   Tasks:")
        for t in self.tasks:
            t.print("      ", self.output_level)
            
    def print_level(self, string, output_level=None):
        if output_level is not None:
            if self.output_level > output_level:
                print(string)
        else:
            if self.output_level > 0:
                print(string)
                
                
    def setOutputLevel(self, level):
        self.output_level = level

            
class Responsibility:
    def __init__(self, string):
        self.name = string
        self.sub_responsiblities = []
        self.success_conditions = []
        self.fail_conditions = []
        self.continuations = []
        self.agents = []
        self.assigned = []
        
    def default_agents(self, beliefs):
        return self.agents
                
    def succeed_or_fail(self, beliefs):
        success_outcome = True
        for b in self.success_conditions:
            if (not beliefs.believes(b)):
                success_outcome = False
                break
        if (len(self.success_conditions) == 0):
            success_outcome = False
        if (success_outcome):
            return True
                
        fail_outcome = True
        for b in self.fail_conditions:
            if (not beliefs.believes(b)):
                fail_outcome =  False
                break
                
        if (len(self.fail_conditions) == 0 ):
            fail_outcome = False
                
        
        return fail_outcome;
        
    def get_continuations(self, beliefs):
        output = []
        for c in self.continuations:
            holds = True
            for cond in c.condition:
                if not beliefs.believes(cond):
                    holds = False
                    break
            if holds:
                for r in c.getContinuation():
                    output.append(r)
        return output
                    
    def addSuccess(self, belief):
        self.success_conditions.append(belief)
        
    def addAllSubSuccesses(self):
        for r in self.sub_responsiblities:
            for s in r.getAllSuccesses():
                self.success_conditions.append(s)
                
    def getAllSuccesses(self):
        return self.success_conditions
        
    def addAllSubFailures(self):
        for r in self.sub_responsiblities:
            for f in r.getAllFailures():
                self.fail_conditions.append(f)
                
    def getAllFailures(self):
        return self.fail_conditions
        
    def getSubResponsibilities(self):
        responsibilities = []
        for r in self.sub_responsiblities:
            responsibilities.append(r)
            for sr in r.getSubResponsibilities():
                responsibilities.append(sr)
        return responsibilities
        
    def addFailure(self, belief):
        self.fail_conditions.append(belief)

    def addContinuation(self, continuation):
        self.continuations.append(continuation)
        
    def addResponsibility(self, responsibility):
        self.sub_responsiblities.append(responsibility)
                    
    def print(self, output_level):
        print("Name: ")
        print(self.name)
        print("\nSub Responsiblities: [")
        for r in self.sub_responsiblities:
            print(r.name)
            print(", ")
        print("]\nSuccess Conditions:")
        for s in self.success_conditions:
            s.print()
        print("\nFail Conditions:")
        for f in self.fail_conditions:
            f.print()
        print("\nContinuations: ")
        for c in self.continuations:
            c.print()
        print("\nDefault Agents: ")
        
    def print_concise(self, indent, output_level):
        if (output_level > 0):
            print(indent + self.name)
            for r in self.sub_responsiblities:
                r.print_concise(indent + " ", output_level)
        
    # Responsibilities are identified by name.  Comparing with anything that
    # is not a Responsibility (e.g. a string) is not equal rather than an
    # AttributeError.
    def __eq__(self, other):
        if not isinstance(other, Responsibility):
            return NotImplemented
        return self.name == other.name

    __hash__ = None

                    
        
class Continuation:
    def __init__(self):
        # print("Initialising continuation")
        self.condition = []
         
    def addCondition(self, criteria):
        self.condition.append(criteria)
        
    def getContinuation(self):
        return []
        
    def print(self):
        print("continuation")
        
class BeliefBase:
    def __init__(self):
        self.beliefs = []
        self.accepted = {}
        self.not_accepted = {}
        self.delegation = {}
        
    def believes(self, belief):
        # add() stores accept, not_accept and delegate messages in their own
        # tables rather than in self.beliefs, so look them up there.
        if isinstance(belief, Accept):
            return belief.agent in self.accepted.get(belief.responsibility, [])
        if isinstance(belief, Not_Accept):
            return belief.agent in self.not_accepted.get(belief.responsibility, [])
        if isinstance(belief, Delegate):
            return [belief.boss, belief.minion] in self.delegation.get(belief.responsibility, [])

        for b in self.beliefs:
            if b.name == belief.name:
                return True
        return False
        
    def doesnt_believe(self, belief):
        for b in self.beliefs:
            if b.name == belief.name:
                return False
        return True
        
    def add(self, belief):
        if (belief.name == "accept"):
            if (belief.responsibility in self.accepted.keys()):
                if belief.agent not in self.accepted[belief.responsibility]:
                    self.accepted[belief.responsibility].append(belief.agent)
            else:
                self.accepted[belief.responsibility] = [belief.agent]
        elif (belief.name == "not_accept"):
            if (belief.responsibility in self.not_accepted.keys()):
                if belief.agent not in self.not_accepted[belief.responsibility]:
                    self.not_accepted[belief.responsibility].append(belief.agent)
            else:
                self.not_accepted[belief.responsibility] = [belief.agent]
        elif (belief.name == "delegate"):
            if (belief.responsibility in self.delegation.keys()):
                if [belief.boss, belief.minion] not in self.delegation[belief.responsibility]:
                    self.delegation[belief.responsibility].append([belief.boss, belief.minion])
            else:
                self.delegation[belief.responsibility] = [[belief.boss, belief.minion]]
        else:
            self.beliefs.append(belief)
        
    def print(self, indent, output_level):
         if output_level > 0:
            if (self.beliefs):
                print(indent + str(self.beliefs))
            if (self.accepted):
                for r in self.accepted:
                    print(indent + r + " accepted by:" + str(self.accepted[r]))
            if (self.not_accepted):
                for r in self.not_accepted:
                    print(indent + "rejected responsibilities:" + str(self.not_accepted[r]))
            if (self.delegation):
                print(indent + "delegated responsibilities:" + str(self.delegation))
        
    def accept(self,r):
        if (r.name in self.accepted.keys()):
            return self.accepted.get(r.name)
        else:
            return []
            
    def not_accept(self,r):
        if (r.name in self.not_accepted.keys()):
            return self.not_accepted.get(r.name)
        else:
            return []
            
    # something fishy here aiming for B |- delegate(r, a_1, a) \land (a_1, a) \in H)
    # let's not worry about minions inititally.
    def delegated_to(self, r, hierarchy):
        if (r.name in self.delegation.keys()):
            print(self.delegation.get(r.name))
            minions = []
            for rel in self.delegation.get(r.name):
                if (rel[1] in hierarchy.get(rel[0])):
                    minions.append(rel[1])
            return minions
        else:
            return []
            
    def setOutputLevel(self, level):
        self.output_level = level

class FakeLogicObject:
    def __init__(self, string):
        self.name = string
        self.positive = True
        # We will use time stamp in the belief base to indicate when the belief appeared
        self.time_stamp = None
        # We will use deadline in success conditions to mean - succeeded before and in fail conditions to mean continues after.
        self.deadline = None
        
    def print(self, indent, output_level):
        if output_level > 0:
            print(indent + self.name)
        
    def __str__(self):
        return self.name
        
    def __repr__(self):
        return self.name
        
    # The fields that make two objects of this kind the same.  Subclasses
    # that carry more information (messages, for instance) extend this.
    # time_stamp and deadline are deliberately left out: the same belief
    # perceived at different times is still the same belief.
    def eq_key(self):
        return (self.name, self.positive)

    def __eq__(self, other):
        # Only objects of exactly the same kind can be equal, so a Not is
        # never equal to the positive belief, and broadcasts of different
        # messages are not equal just because they are all called "broadcast".
        if type(self) is not type(other):
            return NotImplemented
        return self.eq_key() == other.eq_key()

    # Python stops providing a hash once __eq__ is defined.  These objects
    # are mutable, so they are deliberately left unhashable.
    __hash__ = None
        
class Not(FakeLogicObject):
    def __init__(self, string):
        self.name = string
        self.positive = False
        
    def print(self):
        return ("NOT " + self.name)
        
    def __str__(self):
        return ("NOT " + self.name)
        
    def __repr__(self):
        return ("NOT " + self.name)

class Broadcast(FakeLogicObject):
    def __init__(self, m):
        super().__init__("broadcast")
        self.message = m

    def eq_key(self):
        return (self.name, self.message)
        
    def print(self, indent, output_level):
        if output_level > 0:
            print(indent + self.name + "(" + self.message.toString() + ")")

class Accept(FakeLogicObject):
    def __init__(self, ag, r):
        super().__init__("accept")
        self.agent = ag
        self.responsibility = r
        
    def toString(self):
        return ("accept(" + self.agent + ", " + self.responsibility + ")")

    def eq_key(self):
        return (self.name, self.agent, self.responsibility)
        
class Not_Accept(FakeLogicObject):
    def __init__(self, ag, r):
        super().__init__("not_accept")
        self.agent = ag
        self.responsibility = r

    def toString(self):
        return ("not_accept(" + self.agent + ", " + self.responsibility + ")")

    def eq_key(self):
        return (self.name, self.agent, self.responsibility)

class Delegate(FakeLogicObject):
    def __init__(self, ag1, r, ag2):
        super().__init__("delegate")
        self.boss = ag1
        self.minion = ag2
        self.responsibility = r
        
    def toString(self):
        return ("delegate(" + self.boss + " delegated " + self.responsibility + " to " + self.minion + ")")

    def eq_key(self):
        return (self.name, self.boss, self.responsibility, self.minion)

        
class State(FakeLogicObject):
    def __init__(self, ag, res, dgc):
        super().__init__("state")
        self.agent = ag
        self.rs = res
        self.cap = dgc

    def eq_key(self):
        return (self.name, self.agent, self.rs, self.cap)
        
    def toString(self):
        return self.name
        
    def print(self, output_level):
        if output_level > 0:
            print(self.name)
