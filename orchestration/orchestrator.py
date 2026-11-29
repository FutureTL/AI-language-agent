from orchestration.runtimestate import RuntimeState
from curriculum.scenariomanager import ScenarioManager
from curriculum.graph.curriculumgraph import CurriculumGraph


class Orchestrator:

        def __init__(
            self, memory,
            scenario_manager,
            curiculum_graph
        ):

            self.memory = memory
            self.scenario_manager = scenario_manager
            self.curriculum_graph = curiculum_graph

    # right now we have a single scenario that we have built, 
    # this scenario has various scenes, and each scene has various chunks that we want to teach.
        def handle_scene_intro(self):
            # logic to handle scene introduction
            runtime = self.memory["runtime"]
            scene_id = runtime["scene_id"]

            if scene_id == "taxi_interaction":

                return {
                    "type": "scene_intro",

                    "message": (
                        "You have arrived at the airport.\n"
                        "Now you need to talk to a taxi driver "
                        "to reach your hotel."
                    )
                }
        def set_state(
                self,
                new_state
            ):

                self.memory["runtime"]["state"] = (
                    new_state.value
                )

        def advance_chunk(self):

            runtime = self.memory["runtime"]

            runtime["current_chunk_index"] += 1
        
        

        # get current task- every scene has a task which is an array which shows we can have multiple tasks also
        def get_current_task(self):
            runtime = self.memory["runtime"]
            return self.scenario_manager.get_task(
                runtime["scenario_id"],
                runtime["scene_id"],
                runtime["task_id"]
            )

        def get_current_scene_tasks(self):
            runtime = self.memory["runtime"]
            scene = self.scenario_manager.get_scene(
                runtime["scenario_id"],
                runtime["scene_id"]
            )
            return scene["tasks"] if scene else []

        def get_current_task_index(self):
            runtime = self.memory["runtime"]
            tasks = self.get_current_scene_tasks()
            for index, task in enumerate(tasks):
                if task["id"] == runtime["task_id"]:
                    return index
            return None

        def advance_to_next_task_if_needed(self):
            runtime = self.memory["runtime"]
            task = self.get_current_task()
            if task is None:
                return None

            if runtime["flow_step"] >= len(task["conversation_flow"]):
                current_task_index = self.get_current_task_index()
                tasks = self.get_current_scene_tasks()

                if current_task_index is None:
                    return None

                next_task_index = current_task_index + 1
                if next_task_index < len(tasks):
                    next_task = tasks[next_task_index]
                    runtime["task_id"] = next_task["id"]
                    runtime["flow_step"] = 0
                    runtime["current_chunk_index"] = 0
                    return next_task

                runtime["state"] = RuntimeState.SCENE_COMPLETE.value
                return None

            return task

        def get_current_flow_step(self):
            runtime = self.memory["runtime"]
            task = self.advance_to_next_task_if_needed()
            if task is None:
                return None

            step_index = runtime["flow_step"]
            if step_index >= len(task["conversation_flow"]):
                return None

            return task["conversation_flow"][step_index]

        def get_current_chunk(self):
            runtime = self.memory["runtime"]
            flow_step = self.get_current_flow_step()
            if flow_step is None:
                return None

            chunk_index = runtime["current_chunk_index"]
            chunk_array_size = len(flow_step["chunks"])

            if chunk_index >= chunk_array_size:
                runtime["flow_step"] += 1
                runtime["current_chunk_index"] = 0
                flow_step = self.get_current_flow_step()
                if flow_step is None:
                    return None
                chunk_index = 0

            chunk_id = flow_step["chunks"][chunk_index]
            return self.curriculum_graph.get_chunk(chunk_id)



        def handle_teach_chunk(self):
            chunk = self.get_current_chunk()
            if chunk is None:
                return self.handle_scene_complete()

            return {
                "type": "teach_chunk",
                "text": chunk["text"],
                "meaning": chunk["meaning"],
                "pronunciation": chunk["pronunciation"]
            }

        def handle_scene_complete(self):
            return {
                "type": "scene_complete",
                "message": "You have completed the current scene."
            }

        def handle_wait_for_attempt(self):

            return {

                "type": "wait_for_attempt",

                "message": (
                    "Try saying the phrase."
                )
            }
        
        
    
        # this next_action function will be responsible
        # for determining the next state in the runtime.
        def next_action(self):
            runtime = self.memory["runtime"]
            state = runtime["state"]

            if state == RuntimeState.SCENE_INTRO.value:
                return self.handle_scene_intro()
            
            elif state == RuntimeState.TEACH_CHUNK.value:
                return self.handle_teach_chunk()
            
            elif state == RuntimeState.WAIT_FOR_ATTEMPT.value:
                return self.handle_wait_for_attempt()

            elif state == RuntimeState.SCENE_COMPLETE.value:
                return self.handle_scene_complete()

            elif state == RuntimeState.ROLE_PLAY.value:
                return self.handle_roleplay()
            
        
        

        

        