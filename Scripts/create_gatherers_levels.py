"""
Create two levels for the Gatherers simulation comparison:
  - GatherersManual: uses gatherers-sim (Manual FFI processors)
  - GatherersBevyMass: uses gatherers-bevy-mass (dynamic Rust processors)

Each level gets an AGatherersSimActivator actor with the appropriate SimType.
"""

import unreal

LEVELS = [
    {
        "name": "GatherersManual",
        "path": "/Game/Gatherers/GatherersManual",
        "sim_type_name": "MANUAL",
        "ant_count": 100,
        "food_count": 50,
    },
    {
        "name": "GatherersBevyMass",
        "path": "/Game/Gatherers/GatherersBevyMass",
        "sim_type_name": "BEVY_MASS",
        "ant_count": 100,
        "food_count": 50,
    },
]

level_editor = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

# Log available enum values for debugging
unreal.log(f"GatherersSimType members: {dir(unreal.GatherersSimType)}")

for level_info in LEVELS:
    level_path = level_info["path"]
    level_name = level_info["name"]

    # Create a new blank level
    success = level_editor.new_level(level_path)
    if not success:
        unreal.log_error(f"Could not create level {level_path}")
        continue

    # Load the activator class
    activator_class = unreal.load_class(None, "/Script/RustMassGatherers.GatherersSimActivator")
    if activator_class is None:
        unreal.log_error("Could not find AGatherersSimActivator class")
        level_editor.save_current_level()
        continue

    # Spawn actor at origin
    activator = unreal.EditorLevelLibrary.spawn_actor_from_class(
        activator_class, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)
    )

    if activator is None:
        unreal.log_error(f"Failed to spawn activator in {level_name}")
        level_editor.save_current_level()
        continue

    # Set properties
    activator.set_editor_property("AntCount", level_info["ant_count"])
    activator.set_editor_property("FoodCount", level_info["food_count"])

    # Set SimType enum
    try:
        sim_type = getattr(unreal.GatherersSimType, level_info["sim_type_name"])
        activator.set_editor_property("SimType", sim_type)
    except AttributeError:
        unreal.log_warning(f"Could not set SimType to {level_info['sim_type_name']}, listing available: {[x for x in dir(unreal.GatherersSimType) if not x.startswith('_')]}")

    activator.set_actor_label(f"SimActivator_{level_name}")

    # Save the level
    level_editor.save_current_level()
    unreal.log(f"Created level {level_path} with SimType={level_info['sim_type_name']}")

unreal.log("Done creating Gatherers levels")
unreal.SystemLibrary.quit_editor()
