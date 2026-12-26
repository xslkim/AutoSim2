"""Start the dedicated editor viewport at the same pose as Cam_Hero."""

import unreal as ue


def focus_pingjiang():
    editor = ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    world = editor.get_editor_world()
    if not world or world.get_path_name().split(".")[0] != "/Game/CityGen/Maps/PingjiangDemo":
        return
    for actor in ue.get_editor_subsystem(ue.EditorActorSubsystem).get_all_level_actors():
        if actor.get_actor_label() == "Cam_Hero":
            pos, rot = actor.get_actor_location(), actor.get_actor_rotation()
            editor.set_level_viewport_camera_info(pos, rot)
            info = editor.get_level_viewport_camera_info()
            ue.log("AS2_HERO_VIEWPORT " + str(info))
            break


def place_once(dt):
    global attempts
    attempts += 1
    if attempts < 15:
        return True
    focus_pingjiang()
    return False


attempts = 0
if "-ExecutePythonScript=" not in ue.SystemLibrary.get_command_line():
    handle = ue.register_ticker_callback(place_once)
