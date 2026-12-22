import sys
import random
sys.path.insert(0, '../..')

#Agents can do tasks of any colour, but prioritise their own colour: they only
#take on a task of another colour when there is no task of their own colour to
#do, and they finish whatever task they start.

from task_world_generic import *
from responsibility_agent import FakeLogicObject
from priority_task_agent import PriorityTaskAgent

class task_world_priority(task_world_generic):
    def __init__(self, seed, output_file):
        super().__init__(seed, output_file)
        self.output_level = 5
        self.interactive = True
        
        self.green_task_agent = PriorityTaskAgent(self, "green", "green")
        self.green_task_agent.setOutputLevel(self.output_level)
        self.red_task_agent = PriorityTaskAgent(self, "red", "red")
        self.red_task_agent.setOutputLevel(self.output_level)
        self.blue_task_agent = PriorityTaskAgent(self, "blue", "blue")
        self.blue_task_agent.setOutputLevel(self.output_level)

        self.green_task_agent.add_dgc("blue")
        self.green_task_agent.add_dgc("red")
        self.blue_task_agent.add_dgc("red")
        self.blue_task_agent.add_dgc("green")
        self.red_task_agent.add_dgc("blue")
        self.red_task_agent.add_dgc("green")
        self.green_task_agent.add_colour("blue")
        self.green_task_agent.add_colour("red")
        self.red_task_agent.add_colour("blue")
        self.red_task_agent.add_colour("green")
        self.blue_task_agent.add_colour("green")
        self.blue_task_agent.add_colour("red")
        
        self.agents = [self.green_task_agent, self.red_task_agent, self.blue_task_agent]
        self.tasks = {}




if __name__ == "__main__":
    task_world_priority.run_experiment(sys.argv[1])
 
