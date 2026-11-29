import json


class ScenarioManager:

    def __init__(
        self,
        language
    ):

        path = (
            f"curriculum/data/"
            f"{language}/scenarios.json"
        )

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            self.scenarios = json.load(file)


    def get_scenario(
        self,
        scenario_id
    ):

        for scenario in self.scenarios:

            if scenario["id"] == scenario_id:

                return scenario

        return None


    def get_scene(
        self,
        scenario_id,
        scene_id
    ):

        scenario = self.get_scenario(
            scenario_id
        )

        if scenario is None:

            return None


        for scene in scenario["scenes"]:

            if scene["id"] == scene_id:

                return scene

        return None


    def get_task(
        self,
        scenario_id,
        scene_id,
        task_id
    ):

        scene = self.get_scene(
            scenario_id,
            scene_id
        )

        if scene is None:

            return None


        for task in scene["tasks"]:

            if task["id"] == task_id:

                return task

        return None