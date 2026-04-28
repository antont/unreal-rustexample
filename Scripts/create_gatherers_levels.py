"""
Create the GatherersBevyMass level for the Gatherers simulation.

The level gets scene setup (light, sky, ground, camera) and an
AGatherersSimActivator actor that triggers the BevyMass simulation on Play.
"""

import unreal

LEVELS = [
    {
        "name": "GatherersBevyMass",
        "path": "/Game/Gatherers/GatherersBevyMass",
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

    # --- Lighting ---

    light_class = unreal.load_class(None, "/Script/Engine.DirectionalLight")
    if light_class:
        light = el.spawn_actor_from_class(
            light_class, unreal.Vector(0, 0, 500), unreal.Rotator(-45, -30, 0)
        )
        if light:
            light.set_actor_label("Sun")

    sky_light_class = unreal.load_class(None, "/Script/Engine.SkyLight")
    if sky_light_class:
        sky_light = el.spawn_actor_from_class(
            sky_light_class, unreal.Vector(0, 0, 500), unreal.Rotator(0, 0, 0)
        )
        if sky_light:
            sky_light.set_actor_label("SkyLight")

    sky_atmo_class = unreal.load_class(None, "/Script/Engine.SkyAtmosphere")
    if sky_atmo_class:
        sky_atmo = el.spawn_actor_from_class(
            sky_atmo_class, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)
        )
        if sky_atmo:
            sky_atmo.set_actor_label("SkyAtmosphere")

    # --- Ground plane ---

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

    # --- Player start: top-down view over the sim area ---

    player_start_class = unreal.load_class(None, "/Script/Engine.PlayerStart")
    if player_start_class:
        existing = unreal.GameplayStatics.get_all_actors_of_class(
            el.get_editor_world(), player_start_class
        )
        for actor in existing:
            actor.destroy_actor()

        ps = el.spawn_actor_from_class(
            player_start_class, unreal.Vector(0, 0, 800), unreal.Rotator(-70, 0, 0)
        )
        if ps:
            ps.set_actor_label("PlayerStart_TopDown")

    # --- Game mode: spectator for WASD+mouse fly controls ---
    world = el.get_editor_world()
    if world:
        world_settings = world.get_world_settings()
        if world_settings:
            game_mode_class = unreal.load_class(None, "/Script/Engine.GameModeBase")
            if game_mode_class:
                world_settings.set_editor_property("DefaultGameMode", game_mode_class)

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
    activator.set_actor_label(f"SimActivator_{level_name}")

    level_editor.save_current_level()
    unreal.log(f"Created level {level_path}")

unreal.log("Done creating Gatherers levels")
unreal.SystemLibrary.quit_editor()
