from enum import Enum

class RuntimeState(Enum):

    SCENE_INTRO = "scene_intro"

    TEACH_CHUNK = "teach_chunk"

    WAIT_FOR_ATTEMPT = "wait_for_attempt"

    EVALUATE_ATTEMPT = "evaluate_attempt"

    ROLEPLAY = "roleplay"

    TASK_COMPLETE = "task_complete"

    SCENE_COMPLETE = "scene_complete"