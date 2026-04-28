"""Add a GatherersSimActivator to the currently open level."""

import unreal

el = unreal.EditorLevelLibrary

activator_class = unreal.load_class(None, "/Script/RustMassGatherers.GatherersSimActivator")
if activator_class is None:
    unreal.log_error("Could not find AGatherersSimActivator class")
else:
    activator = el.spawn_actor_from_class(
        activator_class, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)
    )
    if activator:
        activator.set_editor_property("AntCount", 100)
        activator.set_editor_property("FoodCount", 50)
        activator.set_actor_label("SimActivator")
        unreal.log("Added GatherersSimActivator (100 ants, 50 food)")
    else:
        unreal.log_error("Failed to spawn activator")
