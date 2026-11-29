import requests
from memory.memoryloader import (
    load_memory, 
    update_memory, 
    save_memory
)
# earlier we had a system prompt that was static. But now, we have made it
# dynamic.
# from memory.informationextraction import extract_memory- this was used earlier when we were directly extracting info from user input and passing it to system prompt generation. But now we have made the process more modular by creating separate functions for each step. So now we will be using this function in our llmbrain.py file to extract info and update memory.
# from memory.informationextraction import NLUProcessor
# from nlu.teachingstrategy import build_teaching_strategy
# from prompt.prompt import (
#     build_introduction_phase_prompt, 
#     build_repetition_phase_prompt
# )
# from curriculum.curriculumselector import CurriculumSelector


from curriculum.graph.curriculumgraph import (
    CurriculumGraph
)
from curriculum.scenariomanager import (
    ScenarioManager
)

from orchestration.orchestrator import (
    Orchestrator
)

from orchestration.runtimestate import (
    RuntimeState
)

from rapidfuzz import fuzz


class LLMBrain:

    def __init__(self):

        self.history = []

        self.curriculum_graph = (
            CurriculumGraph()
        )

        self.scenario_manager = (
            ScenarioManager("spanish")
        )


    def generate_response(
        self,
        user_input
    ):

        memory = load_memory()


        orchestrator = Orchestrator(
            memory,
            self.scenario_manager,
            self.curriculum_graph
        )


        action = orchestrator.next_action()
        print("🧠 Orchestrator decided on action:", action)


        # =====================================
        # SCENE INTRO
        # =====================================

        if action["type"] == "scene_intro":

            reply = action["message"]

            orchestrator.set_state(
                RuntimeState.TEACH_CHUNK
            )
            print("🧠 Orchestrator changed state to:", RuntimeState.TEACH_CHUNK.value)


        # =====================================
        # TEACH CHUNK
        # =====================================

        elif action["type"] == "teach_chunk":

            reply = f"""
                {action["text"]}

                Meaning:
                {action["meaning"]}

                Pronunciation:
                {action["pronunciation"]}
            """

            orchestrator.set_state(
                RuntimeState.WAIT_FOR_ATTEMPT
            )
            print("🧠 Orchestrator changed state to:", RuntimeState.WAIT_FOR_ATTEMPT.value)

        # =====================================
        # WAIT FOR ATTEMPT
        # =====================================

        elif (
            action["type"]
            == "wait_for_attempt"
        ):

            current_chunk = (
                orchestrator.get_current_chunk()
            )
            # print("🧠 Current chunk:", current_chunk)

            expected = (
                current_chunk["text"]
                .lower()
                .strip()
            )
            print("🧠 Expected input:", expected)

            actual = (
                user_input
                .lower()
                .strip()
            )
            print("🧠 Actual input:", actual)


            # VERY SIMPLE evaluation initially
            score = fuzz.ratio(
                expected.lower(),
                actual.lower()
            )
            print("🧠 Fuzz ratio:", score)

            if score > 40:
                success = True

                reply = (
                    "Great job!"
                )

                orchestrator.advance_chunk()

                orchestrator.set_state(
                    RuntimeState.TEACH_CHUNK
                )

            else:

                reply = f"""
                    Try again.

                    {current_chunk["text"]}

                    Pronunciation:
                    {current_chunk["pronunciation"]}
                """


        # =====================================
        # ROLEPLAY
        # =====================================

        elif action["type"] == "roleplay":

            allowed_chunks = (
                action["allowed_chunks"]
            )

            roleplay_prompt = f"""
                You are a Spanish taxi driver.

                The learner ONLY knows these chunks:

                {allowed_chunks}

                Rules:
                - Use these chunks only
                - Keep responses under 6 words
                - Stay in taxi conversation
                - Do not introduce advanced grammar
            """


            messages = [

                {
                    "role": "system",

                    "content": roleplay_prompt
                }

            ] + self.history + [

                {
                    "role": "user",

                    "content": user_input
                }
            ]


            llm_response = requests.post(

                "http://localhost:11434/api/chat",

                json={

                    "model": "qwen",

                    "messages": messages,

                    "stream": False
                }
            )


            response_json = (
                llm_response.json()
            )

            reply = (
                response_json["message"]["content"]
            )


        else:

            reply = (
                "Something went wrong."
            )


        # =====================================
        # SAVE MEMORY
        # =====================================

        save_memory(memory)


        # =====================================
        # SAVE HISTORY
        # =====================================

        self.history.append({

            "role": "user",

            "content": user_input
        })


        self.history.append({

            "role": "assistant",

            "content": reply
        })
        print("🧠 Updated history:", self.history)


        return reply