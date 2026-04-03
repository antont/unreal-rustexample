"""
Create two levels for the Gatherers simulation comparison:
  - GatherersManual: uses gatherers-sim (Manual FFI processors)
  - GatherersBevyMass: uses gatherers-bevy-mass (dynamic Rust processors)

Each level gets an AGatherersSimActivator actor plus basic scene setup
(light, sky, camera) so the ISM ant visualization is visible.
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
el = unreal.EditorLevelLibrary

for level_info in LEVELS:
    level_path = level_info["path"]
    level_name = level_info["name"]

    success = level_editor.new_level(level_path)
    if not success:
        unreal.log_error(f"Could not create level {level_path}")
        continue

    # --- Basic scene setup ---

    # Directional light (sun)
    light_class = unreal.load_class(None, "/Script/Engine.DirectionalLight")
    if light_class:
        light = el.spawn_actor_from_class(
            light_class, unreal.Vector(0, 0, 500), unreal.Rotator(-45, -30, 0)
        )
        if light:
            light.set_actor_label("Sun")

    # Sky light for ambient
    sky_light_class = unreal.load_class(None, "/Script/Engine.SkyLight")
    if sky_light_class:
        sky_light = el.spawn_actor_from_class(
            sky_light_class, unreal.Vector(0, 0, 500), unreal.Rotator(0, 0, 0)
        )
        if sky_light:
            sky_light.set_actor_label("SkyLight")

    # Sky atmosphere for blue sky background
    sky_atmo_class = unreal.load_class(None, "/Script/Engine.SkyAtmosphere")
    if sky_atmo_class:
        sky_atmo = el.spawn_actor_from_class(
            sky_atmo_class, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)
        )
        if sky_atmo:
            sky_atmo.set_actor_label("SkyAtmosphere")

    # Ground plane — a simple cube scaled flat
    plane_class = unreal.load_class(None, "/Script/Engine.StaticMeshActor")
    if plane_class:
        plane = el.spawn_actor_from_class(
            plane_class, unreal.Vector(0, 0, -10), unreal.Rotator(0, 0, 0)
        )
        if plane:
            plane.set_actor_label("Ground")
            mesh_comp = plane.static_mesh_component
            cube_mesh = unreal.load_object(name="/Engine/BasicShapes/Cube.Cube", outer=None)
            if cube_mesh:
                mesh_comp.set_static_mesh(cube_mesh)
                plane.set_actor_scale3d(unreal.Vector(20, 20, 0.1))

    # --- Simulation activator ---
    activator_class = unreal.load_class(None, "/Script/RustMassGatherers.GatherersSimActivator")
    if activator_class is None:
        unreal.log_error("Could not find AGatherersSimActivator class")
        level_editor.save_current_level()
        continue

    activator = el.spawn_actor_from_class(
        activator_class, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)
    )

    if activator is None:
        unreal.log_error(f"Failed to spawn activator in {level_name}")
        level_editor.save_current_level()
        continue

    activator.set_editor_property("AntCount", level_info["ant_count"])
    activator.set_editor_property("FoodCount", level_info["food_count"])
    sim_type = getattr(unreal.GatherersSimType, level_info["sim_type_name"])
    activator.set_editor_property("SimType", sim_type)
    activator.set_actor_label(f"SimActivator_{level_name}")

    level_editor.save_current_level()
    unreal.log(f"Created level {level_path} with SimType={level_info['sim_type_name']}")

unreal.log("Done creating Gatherers levels")
unreal.SystemLibrary.quit_editor()
